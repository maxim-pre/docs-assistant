from pathlib import Path


REPOS_DIR = Path("data/repos")

DOCS_DIRS = {
    "fastapi": REPOS_DIR / "fast_api/docs/en/docs",
    "pydantic": REPOS_DIR / "pydantic/docs",
    "mcp": REPOS_DIR / "mcp/docs",
    "langchain": REPOS_DIR / "langchain/src/oss/langchain",
    "langgraph": REPOS_DIR / "langchain/src/oss/langgraph",
    "docker": REPOS_DIR / "docker/content",
}

REPO_URLS = {
    "fast_api": "https://github.com/fastapi/fastapi.git",
    "pydantic": "https://github.com/pydantic/pydantic.git",
    "mcp": "https://github.com/modelcontextprotocol/modelcontextprotocol.git", 
    "langchain": "https://github.com/langchain-ai/docs.git", 
    "docker": "https://github.com/docker/docs.git", 
    #"azure": "https://github.com/MicrosoftDocs/azure-docs.git", 
}


SKIP_FILES = {
    "release-notes.md",
    "fastapi-people.md",
    "newsletter.md",
    "external-links.md",
    "translation-banner.md",
    "agent-banner.md",
    "_llm-test.md",
}

SKIP_FOLDERS = {
    "includes",      # Docker snippets, not real pages
    "2024-11-05",    # old MCP versions
    "2025-03-26",
    "2025-06-18",
    "2025-11-25",
    "draft",         # unreleased MCP version
}

BASE_URLS = {
    "fastapi": "https://fastapi.tiangolo.com/",
    "pydantic": "https://docs.pydantic.dev/latest/",
    "mcp": "https://modelcontextprotocol.io/",
    "langchain": "https://docs.langchain.com/oss/python/langchain/",
    "langgraph": "https://docs.langchain.com/oss/python/langgraph/",
    "docker": "https://docs.docker.com/",
}

# Sites whose page URLs don't end in "/"
NO_TRAILING_SLASH = {"mcp", "langchain", "langgraph"}

# Folders that are in the repo but not in the public URL
REMOVE_PREFIX = {"docker": "manuals/"}
