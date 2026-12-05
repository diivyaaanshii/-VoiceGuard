import pytest
from pydantic import ValidationError
from src.ingestion.processor import parse_call

def test_empty_turns_rejected():
    with pytest.raises(ValidationError):
        parse_call({"call_id":"x","agent_id":"a","turns":[]})

def test_unknown_speaker_rejected():
    with pytest.raises(ValidationError):
        parse_call({"call_id":"x","agent_id":"a","turns":[{"speaker":"robot","text":"hi"}]})

def test_blank_text_rejected():
    with pytest.raises(ValidationError):
        parse_call({"call_id":"x","agent_id":"a","turns":[{"speaker":"agent","text":""}]})
