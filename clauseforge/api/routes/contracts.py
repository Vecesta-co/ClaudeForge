# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import shutil
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, File, HTTPException, UploadFile

from clauseforge.storage.models import Contract

router = APIRouter()

UPLOAD_DIR = Path("temp/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    contract = Contract.create(
        filename=file.filename,
        original_path=str(file_path)
    )

    return {"contract_id": contract.id, "filename": contract.filename}


@router.get("/{contract_id}")
async def get_contract(contract_id: UUID):
    try:
        contract = Contract.get_by_id(contract_id)
        return {
            "id": contract.id,
            "filename": contract.filename,
            "status": contract.status,
            "uploaded_at": contract.uploaded_at
        }
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")


@router.get("/")
async def list_contracts():
    contracts = Contract.select().order_by(Contract.uploaded_at.desc())
    return [
        {
            "id": c.id,
            "filename": c.filename,
            "status": c.status,
            "uploaded_at": c.uploaded_at
        } for c in contracts
    ]
