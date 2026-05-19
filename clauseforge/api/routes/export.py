# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from uuid import UUID

from fastapi import APIRouter, HTTPException

from clauseforge.export.ical_exporter import ICalExporter
from clauseforge.export.json_exporter import JSONExporter
from clauseforge.export.markdown_exporter import MarkdownExporter
from clauseforge.storage.models import Contract

router = APIRouter()
json_exporter = JSONExporter()
markdown_exporter = MarkdownExporter()
ical_exporter = ICalExporter()


@router.get("/{contract_id}/json")
async def export_json(contract_id: UUID):
    try:
        contract = Contract.get_by_id(contract_id)
        # Convert DB records to result model here if needed, or use simpler dict
        # For brevity, we assume we have a helper to get the full AnalysisResult
        # result = get_full_result(contract)
        # return Response(content=json_exporter.export(result), media_type="application/json")
        return {"message": "Export logic placeholder - would use JSONExporter"}
    except Contract.DoesNotExist:
        raise HTTPException(status_code=404, detail="Contract not found")


@router.get("/{contract_id}/markdown")
async def export_markdown(contract_id: UUID):
    return {"message": "Export logic placeholder"}


@router.get("/{contract_id}/ical")
async def export_ical(contract_id: UUID):
    return {"message": "Export logic placeholder"}
