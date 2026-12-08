import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from claude import CONFIG
from criteria import CRITERIA
from graders import CODE_GRADERS
from judges import RUBRICS, judge
from summarizer import summarize_call
from test_set import CASES


def grade(transcript, summary):
    if summary is None:
        return dict.fromkeys(CRITERIA, "fail")
    code = {name: "pass" if grader(summary) else "fail" for name, grader in CODE_GRADERS.items()}
    return code | {criterion: judge(criterion, transcript, summary) for criterion in RUBRICS}


def run_case(case):
    transcript = Path(f"data/calls/{case['id']}.txt").read_text()
    summary = summarize_call(transcript)
    return case["id"], {"summary": summary, "grades": grade(transcript, summary)}


def main(out):
    with ThreadPoolExecutor(8) as pool:
        cases = dict(pool.map(run_case, CASES))
    results = {"prompt": CONFIG["summary_prompt"], "model": CONFIG["model"], "cases": cases}
    Path(out).parent.mkdir(exist_ok=True)
    Path(out).write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(f"{results['prompt']} on {len(cases)} cases")
    for criterion in CRITERIA:
        passed = sum(case["grades"][criterion] == "pass" for case in cases.values())
        print(f"  {criterion:18} {passed:>3} of {len(cases)}")


if __name__ == "__main__":
    main(sys.argv[1])
