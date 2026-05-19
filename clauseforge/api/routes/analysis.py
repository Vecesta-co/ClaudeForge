# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, HTTPException

from clauseforge.core.orchestrator import ContractOrchestrator
from clauseforge.storage.models import (
    AnalysisJobRecord,
    ClauseRecord,
    Contract,
    ObligationRecord,
)

router = APIRouter()
orchestrator = ContractOrchestrator()


async def run_analysis_task(contract_id: UUID, job_id: UUID):
    try:
        contract = Contract.get_by_id(contract_id)
        job = AnalysisJobRecord.get_by_id(job_id)

        contract.status = "RUNNING"
        contract.save()

        result = await orchestrator.analyze(Path(contract.original_path))

        # Save results to DB
        for clause in result.clauses:
            ClauseRecord.create(
                contract=contract,
                clause_type=clause.clause_type,
                raw_text=clause.raw_text,
                risk_level=clause.risk_level,
                risk_score=clause.risk_score,
                citation_path=clause.citation_path
            )

        for ob in result.obligations:
            ObligationRecord.create(
                contract=contract,
                description=ob.description,
                deadline=ob.deadline,
                responsible_party=ob.responsible_party
            )

        contract.status = "DONE"
        contract.save()

        job.status = "DONE"
        job.save()

    except Exception as e:
        contract = Contract.get_by_id(contract_id)
        contract.status = "ERROR"
        contract.save()

        job = AnalysisJobRecord.get_by_id(job_id)
        job.status = "ERROR"
        job.error_msg = str(e)
        job.save()


@router.post("/{contract_id}/run")
async def run_analysis(contract_id: UUID, background_tasks: BackgroundTasks):
    try:
        contract = Contract.get_by_id(contract_id)
        job = AnalysisJobRecord.create(
            contract=contract,
            status="PENDING"
        )
        background_tasks.add_task(run_analysis_task, contract_id, job.id)
        return {"job_id": job.id, "message": "Analysis started"}
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")


@router.get("/{contract_id}/status")
async def get_status(contract_id: UUID):
    try:
        contract = Contract.get_by_id(contract_id)
        return {"status": contract.status}
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")


@router.get("/{contract_id}/result")
async def get_result(contract_id: UUID):
    try:
        contract = Contract.get_by_id(contract_id)
        if contract.status != "DONE":
            return {"status": contract.status, "message": "Result not ready"}

        clauses = [
            {
                "type": c.clause_type,
                "text": c.raw_text,
                "risk_level": c.risk_level,
                "risk_score": c.risk_score,
                "citation": c.citation_path
            } for c in contract.clauses
        ]

        obligations = [
            {
                "description": o.description,
                "deadline": o.deadline,
                "responsible_party": o.responsible_party
            } for o in contract.obligations
        ]

        return {
            "document_name": contract.filename,
            "clauses": clauses,
            "obligations": obligations
        }
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")

from pydantic import BaseModel
from clauseforge.storage.models import FeedbackRecord
from clauseforge.core.config import settings
from clauseforge.llm.adapter import get_adapter

class ChatRequest(BaseModel):
    query: str

@router.post("/{contract_id}/chat")
async def chat(contract_id: UUID, request: ChatRequest):
    try:
        contract = Contract.get_by_id(contract_id)
        if contract.status != "DONE":
            raise HTTPException(status_code=400, detail="Contract analysis not finished")
        
        # Build context from extracted clauses
        context = "\n".join([f"- {c.clause_type}: {c.raw_text}" for c in contract.clauses])
        prompt = f"Contract Context:\n{context}\n\nUser Question: {request.query}\nAnswer based ONLY on the context."
        
        adapter = get_adapter(settings.LLM_PROVIDER, settings)
        response = await adapter.complete(prompt, system="You are a legal assistant.")
        
        return {"response": response}
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")

class FeedbackRequest(BaseModel):
    clause_id: UUID
    is_correct: str  # "YES" or "NO"
    notes: str = ""

@router.post("/{contract_id}/feedback")
async def submit_feedback(contract_id: UUID, request: FeedbackRequest):
    try:
        # Validate contract exists
        Contract.get_by_id(contract_id)
        clause = ClauseRecord.get_by_id(request.clause_id)
        
        if clause.contract.id != contract_id:
            raise HTTPException(status_code=400, detail="Clause does not belong to this contract")
            
        FeedbackRecord.create(
            clause=clause,
            is_correct=request.is_correct,
            correction_notes=request.notes
        )
        return {"status": "success", "message": "Feedback recorded."}
    except (Contract.DoesNotExist, ClauseRecord.DoesNotExist):
        raise HTTPException(status_code=404, detail="Record not found")
