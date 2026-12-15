"""Check explicit response requirements in a JSON array of paired answers."""
import argparse
import json
import re
from pathlib import Path


def check(answer, required, forbidden):
    if not answer.strip() or not required or any(not s.strip() for s in required + forbidden):
        raise ValueError("Provide an answer and nonempty check phrases")
    def contains(phrase):
        return bool(re.search(r"(?<!\w)" + re.escape(phrase.casefold()) + r"(?!\w)", answer.casefold()))
    missing = [s for s in required if not contains(s)]
    violations = [s for s in forbidden if contains(s)]
    return {"passed": not (missing or violations), "missing": missing, "violations": violations}


def evaluate(cases):
    for case in cases:
        old, new = [check(case[v], case["required"], case["forbidden"]) for v in ("baseline", "candidate")]
        yield dict(id=case["id"], baseline=old, candidate=new,
                   regression=old["passed"] and not new["passed"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path, default=Path(__file__).with_name("answers.json"))
    args = parser.parse_args()
    print(json.dumps(list(evaluate(json.loads(args.file.read_text(encoding="utf8")))), indent=2))
