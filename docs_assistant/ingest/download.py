import subprocess
from pathlib import Path
from config import REPOS_DIR, REPO_URLS


def clone_repo(name: str, url: str):
    destination = REPOS_DIR / name

    if destination.exists():
        print(f"Repository '{name}' already exists. Skipping clone.")
        return

    print(f"{name}: cloning...")
    subprocess.run(
        ["git", "clone", "--depth", "1", url, str(destination)],
        check=True
    )

    return destination



def download_repos():
    for name, url in REPO_URLS.items():
        clone_repo(name, url)



if __name__ == "__main__":
    download_repos()
    



