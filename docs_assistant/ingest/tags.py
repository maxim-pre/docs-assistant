"""Remove settings and layout tags from a page, without changing its code."""

import html
import re

# ```code blocks``` and `inline code`
CODE = re.compile(r"(^[ \t>]*````.*?````$|^[ \t>]*```.*?```[ \t]*$|`[^`\n]+`)", re.M | re.S)

# <!-- comments -->, plus <style> and <script> with everything inside them
HIDDEN = re.compile(r"<!--.*?-->|\{/\*.*?\*/\}|<style.*?</style>|<script.*?</script>", re.S)

# Tags with a title worth keeping: <Tab title="Python"> or {{< tab name="Mac" >}}
TITLE = re.compile(
    r"""(?:<[A-Z]|\{\{[<%])[^<>]*?\s"""
    r"""(?:title|name|label|body|path|caption|text|date)=(["'])(.+?)\1.*?(?:%\}\}|>\}\}|>)""",
    re.S,
)

# {{< docker codes >}}, <Components> and normal HTML tags, but not placeholders like <port>
TAG = re.compile(
    r"\{\{.*?\}\}"
    r"|</?[A-Z][a-z][^<>]*>"
    r"|</?(?:a|abbr|aside|b|blockquote|button|code|details|dfn|div|em|figure|form|h\d|iframe"
    r"|img|input|kbd|li|p|pre|section|small|span|strong|summary|sup|svg|table|tbody|td|th"
    r"|thead|tr|tt|ul|use)\b[^<>]*>",
    re.S,
)
LINE_END = re.compile(r"</(?:p|div|li|tr|h\d|section|summary|pre)>")
COLOUR = re.compile(r"</?(?:font|span|u|b)\b[^>]*>")


def remove_settings(text: str) -> str:
    """Remove the block between --- lines at the top of a page."""
    if not text.startswith("---"):
        return text
    return text.split("\n---", 1)[1]


def clean_code(code: str) -> str:
    """Leave code alone, except for the colours in FastAPI's terminal examples."""
    if code.lstrip().startswith("```console"):
        return COLOUR.sub("", code)
    return code


def clean_prose(text: str) -> str:
    """Remove the tags from normal text, but keep their titles."""
    text = HIDDEN.sub("", text)
    text = TITLE.sub(r"**\2**\n", text)
    text = LINE_END.sub("\n", text)
    text = re.sub(r"<br\s*/?>|</t[dh]>", " ", text)
    text = TAG.sub("", text)
    text = html.unescape(text)  # turns &amp; into &
    return re.sub(r"\n\s*\n\s*\n", "\n\n", text)


def remove_tags(text: str) -> str:
    """Clean a page's normal text and code separately, then rejoin them."""
    parts = CODE.split(text)

    # split() alternates between them: text, code, text, code, text...
    for i, part in enumerate(parts):
        is_code = i % 2 == 1
        parts[i] = clean_code(part) if is_code else clean_prose(part)

    return "".join(parts).strip()
