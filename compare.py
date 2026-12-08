import json
import sys
from pathlib import Path

from criteria import CRITERIA


def passed(results, criterion, ids):
    return sum(results["cases"][case]["grades"][criterion] == "pass" for case in ids)


def main(release_path, candidate_path):
    release = json.loads(Path(release_path).read_text())
    candidate = json.loads(Path(candidate_path).read_text())
    ids = sorted(release["cases"].keys() & candidate["cases"].keys())
    print(f"{'criterion':18} {release['prompt']:>11} {candidate['prompt']:>11}")
    dropped = []
    for criterion in CRITERIA:
        before, after = passed(release, criterion, ids), passed(candidate, criterion, ids)
        print(f"{criterion:18} {before:>11} {after:>11}{'  dropped' if after < before else ''}")
        if after < before:
            dropped.append(criterion)
    total_before = sum(passed(release, criterion, ids) for criterion in CRITERIA)
    total_after = sum(passed(candidate, criterion, ids) for criterion in CRITERIA)
    print(f"{'total':18} {total_before:>11} {total_after:>11}  of {len(ids) * len(CRITERIA)}")
    for criterion in dropped:
        flipped = [
            case
            for case in ids
            if release["cases"][case]["grades"][criterion] == "pass"
            and candidate["cases"][case]["grades"][criterion] != "pass"
        ]
        print(f"\n{criterion} went from pass to fail on: {', '.join(flipped)}")
    if dropped:
        sys.exit(f"\nBlocked: {', '.join(dropped)} dropped against the last release.")
    print("\nNo criterion dropped.")


if __name__ == "__main__":
    main(*sys.argv[1:])
