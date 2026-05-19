# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from clauseforge.ingestion.text_reader import TextReader


def test_text_reader(tmp_path):
    d = tmp_path / "test.txt"
    d.write_text("Hello World", encoding="utf-8")

    reader = TextReader()
    content = reader.read(d)
    assert content == "Hello World"


def test_html_reader(tmp_path):
    d = tmp_path / "test.html"
    d.write_text("<html><body><p>Hello World</p></body></html>", encoding="utf-8")

    reader = TextReader()
    content = reader.read(d)
    assert "Hello World" in content
