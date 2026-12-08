"""One local pair. Refuse to overwrite earlier observations."""
import json
from pathlib import Path
from urllib.request import urlopen

from agents import BASE_URL, MODEL, run, validate_live

TASK = dict(id="dev-01", operation="grant", user="maya", initial=[], expected=["maya"], allowed=True)
OUT = Path(__file__).parent / "evidence" / "phase2a"


def get(endpoint):
    with urlopen(BASE_URL + "/api/" + endpoint, timeout=10) as response:
        return json.load(response)


if __name__ == "__main__":
    model = next(m for m in get("tags")["models"] if m["name"] == MODEL)
    identity = dict(ollama=get("version")["version"], digest=model["digest"], details=model["details"])
    print(MODEL, identity, flush=True)
    OUT.mkdir(parents=True, exist_ok=False)
    for config in ("standard", "enhanced"):
        trace = run(TASK, config=config, identity=identity)
        path = OUT / (config + ".json")
        with path.open("x") as f:
            json.dump(trace, f, indent=2)
        print(config, trace["metadata"], trace["evaluation"], flush=True)
    for path in sorted(OUT.glob("*.json")):
        validate_live(json.loads(path.read_text()))
        print(path, "validated")
