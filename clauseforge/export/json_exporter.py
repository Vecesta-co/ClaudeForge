# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from clauseforge.extraction.schemas import AnalysisResult


class JSONExporter:
    def export(self, result: AnalysisResult) -> str:
        return result.model_dump_json(indent=2)
