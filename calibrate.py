import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from graders import CODE_GRADERS
from judge_1to10 import PASS_SCORE, score
from judges import RUBRICS, judge

LABELS = json.loads(Path("labels/reviewers.json").read_text())


def kappa(people, model):
    n = len(people)
    observed = sum(p == m for p, m in zip(people, model)) / n
    people_counts, model_counts = Counter(people), Counter(model)
    chance = sum(people_counts[label] * model_counts[label] for label in people_counts) / n**2
    return (observed - chance) / (1 - chance)


def verdicts(item):
    transcript = Path(f"data/calls/{item['case']}.txt").read_text()
    found = {criterion: judge(criterion, transcript, item["summary"]) for criterion in RUBRICS}
    return found | {"1to10": "pass" if score(transcript, item["summary"]) >= PASS_SCORE else "fail"}


def acceptable(item):
    labels_pass = all(label == "pass" for label in item["labels"].values())
    return "pass" if labels_pass and all(grader(item["summary"]) for grader in CODE_GRADERS.values()) else "fail"


def report(name, people, model):
    agreed = sum(p == m for p, m in zip(people, model))
    print(f"{name:28} {agreed:>3} of {len(people)}  {kappa(people, model):>6.2f}")


def main():
    with ThreadPoolExecutor(8) as pool:
        found = list(pool.map(verdicts, LABELS))
    print(f"{len(LABELS)} summaries labelled by the team's reviewers\n")
    print(f"{'judge':28} {'agreement':>9}  {'kappa':>6}")
    for criterion in RUBRICS:
        report(criterion, [item["labels"][criterion] for item in LABELS], [verdict[criterion] for verdict in found])
    report("old 1-to-10 (whole summary)", [acceptable(item) for item in LABELS], [verdict["1to10"] for verdict in found])
    print("\nDisagreements:")
    for item, verdict in zip(LABELS, found):
        for criterion in RUBRICS:
            if item["labels"][criterion] != verdict[criterion]:
                print(f"  {item['source']:10} {item['case']:28} {criterion:18} people {item['labels'][criterion]:7} judge {verdict[criterion]}")


if __name__ == "__main__":
    main()
