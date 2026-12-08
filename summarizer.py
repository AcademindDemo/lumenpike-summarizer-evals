import json
import logging
import sys
from pathlib import Path

from claude import CONFIG, client, reply_text

logger = logging.getLogger("lumenpike.summarizer")
REFUSAL_OPENERS = ("I can't", "I cannot", "I'm not able")
CALL_LOG = Path("logs/calls.jsonl")


def summarize_call(transcript, prompt=CONFIG["summary_prompt"]):
    request = {
        "model": CONFIG["model"],
        "max_tokens": 4096,
        "system": Path(f"prompts/{prompt}.txt").read_text(),
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {"type": "text", "media_type": "text/plain", "data": transcript},
                        "title": "Call transcript",
                        "citations": {"enabled": True},
                    },
                    {"type": "text", "text": "Summarize this call."},
                ],
            }
        ],
    }
    response = client.messages.create(**request)
    log_call(prompt, request, response)
    if response.stop_reason == "refusal":
        logger.warning("refusal: %s", response.stop_details)
        return None
    summary = reply_text(response)
    if summary.startswith(REFUSAL_OPENERS):
        logger.warning("refusal in text: %s", summary)
        return None
    return summary


def log_call(prompt, request, response):
    CALL_LOG.parent.mkdir(exist_ok=True)
    entry = {
        "request_id": response._request_id,
        "prompt": prompt,
        "request": request,
        "response": response.model_dump(mode="json"),
    }
    with CALL_LOG.open("a") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    print(summarize_call(Path(sys.argv[1]).read_text(), *sys.argv[2:]))
