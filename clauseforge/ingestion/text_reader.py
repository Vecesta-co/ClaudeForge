# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from pathlib import Path

from bs4 import BeautifulSoup


class TextReader:
    def read(self, path: Path) -> str:
        extension = path.suffix.lower()

        with open(path, encoding="utf-8", errors="ignore") as f:
            content = f.read()

        if extension == ".html":
            soup = BeautifulSoup(content, "html.parser")
            return soup.get_text(separator="\n")

        return content
