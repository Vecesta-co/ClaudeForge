# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from unittest.mock import MagicMock

import pytest

from clauseforge.core.config import LLMProvider, Settings
from clauseforge.llm.adapter import LLMAdapter


@pytest.fixture
def sample_contract_text():
    return """
    EMPLOYMENT AGREEMENT
    
    This agreement is between Company A and Employee B.
    
    1. TERMINATION. This agreement may be terminated by either party with 30 days notice.
    
    2. INDEMNITY. The Employee shall indemnify the Company for all losses arising from their gross negligence.
    
    3. PAYMENT. The Company shall pay the Employee $5000 per month, net 30.
    
    [PAGE 2]
    4. JURISDICTION. This agreement is governed by the laws of New York.
    """


@pytest.fixture
def mock_adapter():
    adapter = MagicMock(spec=LLMAdapter)
    adapter.complete.return_value = '[]'
    adapter.is_available.return_value = True
    return adapter


@pytest.fixture
def test_settings():
    return Settings(
        LLM_PROVIDER=LLMProvider.OLLAMA,
        DATABASE_URL="sqlite:///:memory:"
    )
