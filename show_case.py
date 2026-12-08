import json
import sys
from pathlib import Path


def main(release_path, candidate_path, case):
    print(Path(f"data/calls/{case}.txt").read_text())
    for path in (release_path, candidate_path):
        results = json.loads(Path(path).read_text())
        found = results["cases"][case]
        failed = [criterion for criterion, grade in found["grades"].items() if grade != "pass"]
        print(f"--- {results['prompt']}, not passed: {', '.join(failed) or 'none'}")
        print(found["summary"], end="\n\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
