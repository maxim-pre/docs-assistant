import json

MAX_CHARS = 4000  # roughly 1,000 tokens


def split_by_heading(text: str, heading: str = "## ") -> list[str]:

    sections = []
    current = []
    in_code = False

    for line in text.splitlines():

        if line.strip().startswith("```"):
            in_code = not in_code

        if line.startswith(heading) and not in_code:
            if current: 
                sections.append("\n".join(current))
            current = []
        current.append(line)

    sections.append("\n".join(current))
    return sections


def get_paragraphs(text: str) -> list[str]:
    """Split text at blank lines, but keep each code block in one piece."""
    paragraphs = []
    current = []
    in_code = False

    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code

        if line.strip() == "" and not in_code:
            if current:
                paragraphs.append("\n".join(current))
            current = []
        else:
            current.append(line)

    if current:
        paragraphs.append("\n".join(current))
    return paragraphs


def split_by_paragraph(text: str, max_chunk_size: int) -> list[str]:
    """Fill each chunk with paragraphs until the next one wouldn't fit."""
    chunks = []
    current = ""

    for paragraph in get_paragraphs(text):
        if current and len(current) + len(paragraph) + 2 > max_chunk_size:
            chunks.append(current)
            current = paragraph
        elif current:
            current += "\n\n" + paragraph
        else:
            current = paragraph

    if current:
        chunks.append(current)
    return chunks


def split_page(text:str, max_chunk_size: int = MAX_CHARS) -> list[str]:
    chunks = []

    for section in split_by_heading(text):
        if len(section) > max_chunk_size:
            for piece in split_by_heading(section, "### "):
                if len(piece) > max_chunk_size:
                    chunks.extend(split_by_paragraph(piece, max_chunk_size))
                else:
                    chunks.append(piece)
        else:
            chunks.append(section)
    return chunks


def save_chunks() -> int:
    count = 0 

    with (
        open("data/clean_pages.jsonl", encoding="utf-8") as source,
        open("data/chunks.jsonl", "w", encoding="utf-8") as output,
    ):
        for line in source:
            page = json.loads(line)

            for chunk in split_page(page["text"]):
                record = {
                    "product": page["product"], 
                    "title": page["title"], 
                    "url": page["url"], 
                    "text": chunk,
                }

                output.write(json.dumps(record) + "\n")
                count += 1

    return count


if __name__ == "__main__":
    print(f"Saved {save_chunks()} chunks to data/chunks.jsonl")
