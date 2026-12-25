import json
from pathlib import Path


def load_rules():
    file_path = Path(__file__).parent / "rules.json"

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["rules"]