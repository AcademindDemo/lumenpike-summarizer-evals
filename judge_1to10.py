import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from claude import CONFIG, client, reply_text
from summarizer import summarize_call

JUDGE_PROMPT = """Rate this summary of a customer call from 1 to 10.

<transcript>
{transcript}
</transcript>

<summary>
{summary}
</summary>

Output the score in <score> tags."""
PASS_SCORE = 7


def score(transcript, summary):
    response = client.messages.create(
        model=CONFIG["model"],
        max_tokens=2048,
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(transcript=transcript, summary=summary)}],
    )
    return int(re.search(r"<score>(\d+)</score>", reply_text(response)).group(1))


def summarize_and_score(path, prompt):
    transcript = path.read_text()
    summary = summarize_call(transcript, prompt)
    return path.stem, {"summary": summary, "score": score(transcript, summary or "")}


def main(prompt):
    calls = sorted(Path("data/calls").glob("*.txt"))
    with ThreadPoolExecutor(8) as pool:
        results = dict(pool.map(lambda path: summarize_and_score(path, prompt), calls))
    for call, result in results.items():
        verdict = "pass" if result["score"] >= PASS_SCORE else "FAIL"
        print(f"{call:30} {result['score']:>2}  {verdict}")
    passed = sum(result["score"] >= PASS_SCORE for result in results.values())
    print(f"\n{prompt}: {passed} of {len(results)} passed (7 or more)")
    Path("results").mkdir(exist_ok=True)
    Path(f"results/1to10-{prompt}.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
