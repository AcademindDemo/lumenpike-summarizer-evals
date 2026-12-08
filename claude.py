import json
from pathlib import Path

import anthropic

client = anthropic.Anthropic()
CONFIG = json.loads(Path("config/production.json").read_text())


def reply_text(response):
    return "".join(block.text for block in response.content if block.type == "text")
