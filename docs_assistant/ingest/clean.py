import json
import re
from pathlib import Path

import yaml

from config import REPOS_DIR
from docs_assistant.ingest.tags import remove_settings, remove_tags

INPUT_FILE = Path("data/pages.jsonl")
OUTPUT_FILE = Path("data/clean_pages.jsonl")

FASTAPI_DOCS = REPOS_DIR / "fast_api/docs/en"
LANGCHAIN_SRC = REPOS_DIR / "langchain/src"
DOCKER_INCLUDES = REPOS_DIR / "docker/content/includes"
DOCKER_CONFIG = REPOS_DIR / "docker/hugo.yaml"

# Matches: import SomeName from '/snippets/some-file.mdx';
SNIPPET_IMPORT = re.compile(
    r"""^import (.+) from ['"]/(snippets/.+)['"];?[ \t]*$""", re.MULTILINE
)

# Matches: {{% include "compose/watch.md" %}}
DOCKER_INCLUDE = re.compile(r'\{\{% include "(.+?)" %\}\}')

# Matches: {{% param "compose_version" %}}
DOCKER_PARAM = re.compile(r'\{\{[%<]\s*param\s+"?([\w.-]+)"?\s*[%>]\}\}')

# Matches: {{% question title="Can I use Docker?" level="3" %}}
DOCKER_QUESTION = re.compile(r'\{\{% question title="(.+?)".*?%\}\}')

# Matches: ::: pydantic.aliases (and any indented options below it)
API_REFERENCE = re.compile(r"^::: .*(?:\n+[ \t]+.*)*", re.MULTILINE)


def clean_fastapi(text: str) -> str:
    """Replace {* file.py *} lines with the code from that file."""
    new_lines = []

    for line in text.splitlines():
        if line.strip().startswith("{*"):
            code_path = FASTAPI_DOCS / line.split()[1]
            code = code_path.read_text(encoding="utf-8").strip()
            line = f"```python\n{code}\n```"
        new_lines.append(line)

    return "\n".join(new_lines)


def remove_javascript(text: str) -> str:
    """Drop :::js sections, and keep the contents of :::python ones."""
    new_lines = []
    in_javascript = False

    for line in text.splitlines():
        marker = line.strip()
        if marker == ":::js":
            in_javascript = True
        elif marker in {":::python", ":::"}:
            in_javascript = False
        elif not in_javascript:
            new_lines.append(line)

    return "\n".join(new_lines)


def clean_langchain(text: str) -> str:
    """Keep the Python version, and replace snippet tags with their contents."""
    text = remove_javascript(text)

    for name, snippet_path in SNIPPET_IMPORT.findall(text):
        # .jsx files are interactive widgets, so they have no text to add
        if snippet_path.endswith(".mdx"):
            snippet = (LANGCHAIN_SRC / snippet_path).read_text(encoding="utf-8")
            # A snippet can contain other snippets, so clean it the same way
            text = text.replace(f"<{name} />", clean_langchain(snippet))

    return SNIPPET_IMPORT.sub("", text)


def docker_params(text: str) -> dict:
    """Return the values a Docker page can use, such as version numbers."""
    params = yaml.safe_load(DOCKER_CONFIG.read_text(encoding="utf-8"))["params"]

    # A page can also define its own values in its settings
    if text.startswith("---"):
        settings = yaml.safe_load(text.split("\n---", 1)[0]) or {}
        params = params | settings | settings.get("params", {})

    return params


def clean_docker(text: str) -> str:
    """Fill in {{% include "file.md" %}} and {{% param "name" %}}."""

    def read_include(match: re.Match) -> str:
        return (DOCKER_INCLUDES / match.group(1)).read_text(encoding="utf-8")

    text = DOCKER_INCLUDE.sub(read_include, text)
    text = DOCKER_QUESTION.sub(r"### \1", text)  # turn FAQ questions into headings

    # Reading the settings is slow, so only do it when they're needed
    if DOCKER_PARAM.search(text):
        params = docker_params(text)
        text = DOCKER_PARAM.sub(lambda match: str(params[match.group(1)]), text)

    return text


# MCP and Pydantic aren't listed because they don't include other files this way
CLEANERS = {
    "fastapi": clean_fastapi,
    "langchain": clean_langchain,
    "langgraph": clean_langchain,
    "docker": clean_docker,
}


def clean_pages() -> int:
    """Clean every page, save the ones with text and return the count."""
    count = 0

    with (
        open(INPUT_FILE, encoding="utf-8") as source,
        open(OUTPUT_FILE, "w", encoding="utf-8") as output,
    ):
        for line in source:
            page = json.loads(line)

            cleaner = CLEANERS.get(page["product"])
            if cleaner:
                page["text"] = cleaner(page["text"])

            page["text"] = remove_settings(page["text"])
            page["text"] = API_REFERENCE.sub("", page["text"])
            page["text"] = remove_tags(page["text"])

            # Some pages only had settings or a redirect, so nothing is left
            if not page["text"]:
                continue

            output.write(json.dumps(page) + "\n")
            count += 1

    return count


if __name__ == "__main__":
    print(f"Cleaned {clean_pages()} pages and saved them to {OUTPUT_FILE}")
