from pathlib import Path 
from config import (
    BASE_URLS,
    DOCS_DIRS,
    NO_TRAILING_SLASH,
    REMOVE_PREFIX,
    SKIP_FILES,
    SKIP_FOLDERS
)


DOC_SUFFIXES = {".md", ".mdx"}

def find_pages(docs_dir: Path):

    if not docs_dir.is_dir():
        raise FileNotFoundError(f"docs folder not found: {docs_dir}")

    pages = []

    for path in docs_dir.rglob("*"):
        if path.suffix not in DOC_SUFFIXES:
            continue
        if path.name in SKIP_FILES:
            continue

        parts = path.relative_to(docs_dir).parts
        if not SKIP_FOLDERS.isdisjoint(parts):
            continue
        
        pages.append(path)

    return sorted(pages)


def page_url(page: Path, name: str):
    relative = page.relative_to(DOCS_DIRS[name]).with_suffix("")

    # An index page is published at its folder's URL
    if relative.name in {"index", "_index"}:
        relative = relative.parent

    url_path = relative.as_posix()
    if url_path == ".":
        return BASE_URLS[name]

    url_path = url_path.removeprefix(REMOVE_PREFIX.get(name, ""))
    ending = "" if name in NO_TRAILING_SLASH else "/"
    return BASE_URLS[name] + url_path + ending



if __name__ == "__main__":
    for name, docs_dir in DOCS_DIRS.items():
        print(f"{name}: {len(find_pages(docs_dir))} pages")