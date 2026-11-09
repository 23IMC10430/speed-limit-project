"""DecisionLogKeeper: stores every decision, fallback and override (NFR11, decision 8).

Each entry is one JSON line. Every entry contains the hash of the previous entry
(hash chain), so a later change of an entry can be detected (tamper-evident).
"""
import hashlib
import json
from datetime import datetime

from src import config


class DecisionLogKeeper:
    def __init__(self, path=config.DECISION_LOG_FILE):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, entry_type, **data):
        entries = self.read_all()
        previous_hash = entries[-1]["hash"] if entries else "start"
        entry = {"timestamp": datetime.now().isoformat(timespec="seconds"), "type": entry_type, **data,
                 "previous_hash": previous_hash}
        entry["hash"] = _hash(entry)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")
        return entry

    def read_all(self):
        if not self.path.exists():
            return []
        with open(self.path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def read_recent(self, count=20):
        return list(reversed(self.read_all()[-count:]))

    def active_override(self):
        """Return the limit of the latest override if it has not been cleared, else None."""
        for entry in reversed(self.read_all()):
            if entry["type"] == "override":
                return entry["limit"]
            if entry["type"] == "override_cleared":
                return None
        return None

    def is_intact(self):
        """Check the hash chain: False if any entry was changed afterwards."""
        previous_hash = "start"
        for entry in self.read_all():
            stored_hash = entry.pop("hash")
            if entry["previous_hash"] != previous_hash or _hash(entry) != stored_hash:
                return False
            previous_hash = stored_hash
        return True


def _hash(entry):
    content = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(content, sort_keys=True, default=str).encode("utf-8")).hexdigest()
