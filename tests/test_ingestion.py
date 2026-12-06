import json
import pytest
from src.ingestion import load_transcripts

def test_load_csv(tmp_path):
    p = tmp_path / "sample.csv"
    p.write_text("conversation_id,speaker,text\nc1,agent,Hello\n", encoding="utf-8")
    assert load_transcripts(p)[0].conversation_id == "c1"

def test_rejects_missing_fields(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps([{"conversation_id": "x", "text": "hi"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        load_transcripts(p)
