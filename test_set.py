import json
from collections import Counter
from pathlib import Path

from criteria import CRITERIA

CASES = json.loads(Path("data/cases.json").read_text())

if __name__ == "__main__":
    print("Criteria, each pass or fail:")
    for name, rule in CRITERIA.items():
        print(f"  {name:18} {rule}")
    print(f"\nTest set: {len(CASES)} cases")
    for kind, count in Counter(case["kind"] for case in CASES).items():
        print(f"  {kind:13} {count}")
    for case in CASES:
        if case["kind"] != "common":
            print(f"  {case['id']:24} {case['why']}")
