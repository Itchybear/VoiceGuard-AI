from __future__ import annotations
import csv, json
from pathlib import Path
from .models import Utterance

REQUIRED = {"conversation_id", "speaker", "text"}

def load_transcripts(path: str | Path) -> list[Utterance]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    if p.suffix.lower() == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    elif p.suffix.lower() == ".json":
        raw = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("JSON input must be a list of utterance objects")
        rows = raw
    else:
        raise ValueError("Only .csv and .json transcript files are supported")
    utterances = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or not REQUIRED.issubset(row):
            raise ValueError(f"Row {index} must contain conversation_id, speaker and text")
        cid, speaker, body = (str(row[k]).strip() for k in ("conversation_id", "speaker", "text"))
        if not cid or not speaker or not body:
            raise ValueError(f"Row {index} contains an empty required field")
        utterances.append(Utterance(cid, speaker.lower(), body, str(row.get("timestamp", ""))))
    if not utterances:
        raise ValueError("No transcript utterances found")
    return utterances
