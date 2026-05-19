# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import json
import logging
from difflib import SequenceMatcher

from pydantic import TypeAdapter

from clauseforge.extraction.schemas import ExtractedClause
from clauseforge.llm.adapter import LLMAdapter

logger = logging.getLogger(__name__)

GLOBAL_CONTEXT_PROMPT = """You are an expert legal AI. Analyze the FIRST FEW PAGES of this contract to extract 'Defined Terms' and 'Parties'.
Output ONLY a JSON object with two keys:
1. "parties": A concise list of the entities involved.
2. "defined_terms": A brief dictionary/list of core definitions (e.g., 'Services', 'Confidential Info').
Keep it extremely concise.

Text:
---
{text}
---
JSON:"""

EXTRACTION_PROMPT = """You are an expert legal AI. Extract key clauses from the following contract text.
Global Contract Context (Parties & Definitions):
{global_context}

For each clause, provide:
1. clause_type: One of (INDEMNITY, LIABILITY_CAP, AUTO_RENEWAL, TERMINATION, IP_ASSIGNMENT, JURISDICTION, FORCE_MAJEURE, PAYMENT_TERMS, CONFIDENTIALITY, DISPUTE_RESOLUTION, NON_COMPETE, GOVERNING_LAW)
2. raw_text: The exact text from the contract.
3. normalized_text: A concise summary of the clause's legal effect.

Output ONLY a JSON array of objects.
Text:
---
{text}
---
JSON:"""

REPAIR_PROMPT = """The following JSON was malformed. Please fix it and return ONLY the valid JSON array of clause objects.
Malformed JSON:
{json_text}
"""


class ClauseExtractor:
    def __init__(self, chunk_size: int = 3000, overlap: int = 500) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    async def extract(self, text: str, adapter: LLMAdapter) -> list[ExtractedClause]:
        chunks = self._chunk_text(text)
        all_clauses = []
        
        global_context = "No context extracted."
        if chunks:
            # Pass 1: Extract context from the first chunk
            context_prompt = GLOBAL_CONTEXT_PROMPT.format(text=chunks[0])
            try:
                context_response = await adapter.complete(context_prompt, system="You extract legal metadata.")
                global_context = self._parse_json_raw(context_response)
                global_context = json.dumps(global_context)
            except Exception as e:
                logger.warning(f"Failed to extract global context: {e}")

        for chunk in chunks:
            prompt = EXTRACTION_PROMPT.format(text=chunk, global_context=global_context)
            response = await adapter.complete(prompt, system="You are a legal extraction engine.")

            try:
                clauses = self._parse_response(response)
                all_clauses.extend(clauses)
            except Exception as e:
                logger.error(f"Failed to parse LLM response: {e}. Retrying with repair...")
                repair_prompt = REPAIR_PROMPT.format(json_text=response)
                repaired_response = await adapter.complete(repair_prompt, system="You fix broken JSON.")
                try:
                    clauses = self._parse_response(repaired_response)
                    all_clauses.extend(clauses)
                except Exception as e2:
                    logger.error(f"Repair failed: {e2}. Raw output: {repaired_response}")

        return all_clauses

    def _chunk_text(self, text: str) -> list[str]:
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = []
        current_len = 0

        for para in paragraphs:
            if current_len + len(para) > self.chunk_size and current_chunk:
                chunks.append("\n\n".join(current_chunk))
                current_chunk = [current_chunk[-1]] if current_chunk else []
                current_len = len(current_chunk[0]) if current_chunk else 0

            current_chunk.append(para)
            current_len += len(para) + 2

        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        return chunks

    def _parse_json_raw(self, response: str) -> dict:
        clean_json = response.strip()
        if "```json" in clean_json:
            clean_json = clean_json.split("```json")[1].split("```")[0].strip()
        elif "```" in clean_json:
            clean_json = clean_json.split("```")[1].strip()
        return json.loads(clean_json)

    def _parse_response(self, response: str) -> list[ExtractedClause]:
        # Basic JSON extraction from markdown or raw text
        clean_json = response.strip()
        if "```json" in clean_json:
            clean_json = clean_json.split("```json")[1].split("```")[0].strip()
        elif "```" in clean_json:
            clean_json = clean_json.split("```")[1].strip()

        data = json.loads(clean_json)
        adapter = TypeAdapter(list[ExtractedClause])
        return adapter.validate_python(data)
