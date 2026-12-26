"""Checks for new releases of Microsoft SEAL and SEAL-Python and moves the pins to them.

Reads the latest releases from the GitHub API. If either is newer than versions.env, rewrites versions.env and the
package version in pyproject.toml (the SEAL version; .postN when only SEAL-Python changed), and prints the new package
version (nothing when the pins are current). The upstream workflow then opens a pull request, whose CI builds and
tests every wheel.
"""

import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOS = {"SEAL_TAG": "microsoft/SEAL", "SEAL_PYTHON_TAG": "Huelse/SEAL-Python"}


def latest_tag(repo: str) -> str:
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/tags?per_page=100",
                                     headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        tags = [tag["name"] for tag in json.load(response)]
    return max((tag for tag in tags if re.fullmatch(r"v\d+(\.\d+)+", tag)), key=key)


def key(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", tag))


def next_version(current: str, seal: str) -> str:
    base, _, post = current.partition(".post")
    return seal if base != seal else f"{seal}.post{int(post or 0) + 1}"


def main() -> None:
    env = ROOT / "versions.env"
    text = env.read_text(encoding="utf-8")
    pins = dict(re.findall(r"^([A-Z_]+)=(\S+)$", text, flags=re.MULTILINE))
    changed = False
    for name, repo in REPOS.items():
        tag = latest_tag(repo)
        if key(tag) > key(pins[name]):
            text = re.sub(rf"^{name}=\S+$", f"{name}={tag}", text, flags=re.MULTILINE)
            pins[name] = tag
            changed = True
    if not changed:
        return
    env.write_text(text, encoding="utf-8", newline="\n")
    pyproject = ROOT / "pyproject.toml"
    project = pyproject.read_text(encoding="utf-8")
    current = re.search(r'^version = "([^"]+)"$', project, flags=re.MULTILINE).group(1)
    version = next_version(current, pins["SEAL_TAG"].lstrip("v"))
    pyproject.write_text(project.replace(f'version = "{current}"', f'version = "{version}"', 1),
                         encoding="utf-8", newline="\n")
    print(version)


if __name__ == "__main__":
    main()
