import pytest
from app.utils.lexicon import LexiconAdapter

@pytest.fixture
def lexicon():
    return LexiconAdapter()

def test_normalize_location(lexicon):
    """Test location normalization"""
    result = lexicon.normalize_location("uci")
    assert "UCI" in result

def test_normalize_priority(lexicon):
    """Test priority normalization"""
    assert lexicon.normalize_priority("urgente") == "URGENTE"
    assert lexicon.normalize_priority("stat") == "STAT"
