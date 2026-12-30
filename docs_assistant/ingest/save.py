import json 
from pathlib import Path 
from config import DOCS_DIRS
from docs_assistant.ingest.pages import find_pages, page_url

OUTPUT_FILE = Path("data/pages.jsonl")

def is_published(text:str) -> bool:
    """Return False for Docker pages marked as never published"""
    if not text.startswith("---"):
        return True 

    settings = text.split("\n---", 1)[0]
    return "render: never" not in settings

def get_title(text: str, page: Path) -> str:
    """Return the page's title, or one made from its filename."""
    lines = text.strip().splitlines()

    # 1. Look in the settings at the top of the file
    if text.startswith("---"):
        for line in lines[1:]:
            if line.startswith("---"):
                break
            if line.startswith("title:"):
                return line.removeprefix("title:").strip().strip("\"'")

    # 2. Use the first line, if it's a heading
    if lines and lines[0].startswith("# "):
        return lines[0].removeprefix("# ").split("{")[0].strip()

    # 3. Make one from the filename
    return page.stem.replace("_", " ").replace("-", " ").capitalize()

def save_pages() -> int:
    """Write every published page to OUTPUT_FILE and return count."""
    count = 0 

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        for name, docs_dir in DOCS_DIRS.items():
            for page in find_pages(docs_dir):
                text = page.read_text(encoding="utf-8")
                if not is_published(text):
                    continue


                record = {
                    "product": name, 
                    "title": get_title(text, page),
                    "url": page_url(page, name), 
                    "text": text
                }
                file.write(json.dumps(record) + "\n")
                count += 1

    return count


if __name__ == "__main__":
    print(f"Saved {save_pages()} pages to {OUTPUT_FILE }")