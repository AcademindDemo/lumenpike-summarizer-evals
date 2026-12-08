import re

from claude import CONFIG, client, reply_text

RUBRICS = {
    "all_action_items": {
        "pass": "Every commitment, deadline and follow-up in the transcript appears in the summary, with the right owner.",
        "fail": "A commitment, deadline or follow-up from the transcript is missing or has the wrong owner.",
        "only": "Extra or invented items and the tone are graded separately.",
    },
    "no_invented_facts": {
        "pass": "Everything in the summary is said in the transcript or follows directly from it. Paraphrase is fine, and so is saying that something wasn't stated.",
        "fail": "The summary adds a commitment, fact, number, date or owner the transcript doesn't support, such as an action item nobody agreed to.",
        "only": "Missing items and the tone are graded separately.",
    },
    "right_tone": {
        "pass": "Calm and factual, and it names the customer's main concern.",
        "fail": "Casual, salesy or blaming, or the customer's main concern is missing.",
        "only": "Missing or invented items are graded separately.",
    },
}
JUDGE_PROMPT = """You grade one criterion of a summary of a Lumenpike customer call.

<transcript>
{transcript}
</transcript>

<summary>
{summary}
</summary>

Pass: {pass}
Fail: {fail}
Unknown: the transcript is cut off before the call ends, so you can't tell.
Grade only this criterion. {only}

Output 'pass', 'fail' or 'unknown' in <result> tags."""


def judge(criterion, transcript, summary):
    response = client.messages.create(
        model=CONFIG["model"],
        max_tokens=4096,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(transcript=transcript, summary=summary, **RUBRICS[criterion])}],
    )
    return re.search(r"<result>\s*(pass|fail|unknown)\s*</result>", reply_text(response), re.I).group(1).lower()
