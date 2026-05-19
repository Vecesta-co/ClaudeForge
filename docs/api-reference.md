# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# API Reference

The ClauseForge API is built with FastAPI. You can access the interactive OpenAPI documentation at `/docs` on your running instance.

## Contracts
### POST `/contracts/upload`
Upload a contract file.
- **Request**: `multipart/form-data` with `file` field.
- **Response**: `{"contract_id": "UUID", "filename": "string"}`

### GET `/contracts/`
List all contracts.

## Analysis
### POST `/analysis/{contract_id}/run`
Trigger analysis for a contract.
- **Response**: `{"job_id": "UUID", "message": "Analysis started"}`

### GET `/analysis/{contract_id}/result`
Get the full analysis result.

## Export
### GET `/export/{contract_id}/json`
Download result as JSON.
