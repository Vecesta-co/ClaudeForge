# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import re

from clauseforge.extraction.schemas import ExtractedClause


class CitationMapper:
    def map(self, clause: ExtractedClause, original_text: str) -> ExtractedClause:
        """Find the exact page and paragraph number for a clause."""
        # Search for the raw text in the original text to get offsets
        match = re.search(re.escape(clause.raw_text[:100]), original_text)
        if match:
            clause.start_char = match.start()
            clause.end_char = match.start() + len(clause.raw_text)

            # Estimate page and paragraph
            text_before = original_text[:clause.start_char]

            # Pages are marked as [PAGE N] in our reader
            page_matches = re.findall(r"\[PAGE (\d+)\]", text_before)
            page_num = int(page_matches[-1]) if page_matches else 1

            # Paragraphs are separated by double newlines
            paragraphs = text_before.split("\n\n")
            para_num = len(paragraphs)

            clause.page_number = page_num
            clause.citation_path = f"Page {page_num}, ¶{para_num}"
        else:
            clause.citation_path = "Exact source location not found"

        return clause
