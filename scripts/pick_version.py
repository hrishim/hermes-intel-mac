"""Decide which Hermes version to build, if any.

By hand: the version asked for, or the latest stable one.
On the daily run: the latest stable version, if we have not published it yet.
"""
import json
import os
import re
import subprocess
import sys

UPSTREAM = "NousResearch/hermes-agent"
# Two digits at most, because old releases were named by date, such as v2026.9.24.
STABLE = re.compile(r"v(\d{1,2})\.(\d+)\.(\d+)")


def releases(repo):
    out = subprocess.run(
        ["gh", "api", "--paginate", f"repos/{repo}/releases?per_page=100", "--jq",
         ".[] | {tag: .tag_name, pre: .prerelease, draft: .draft}"],
        check=True, capture_output=True, text=True).stdout
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def number(tag):
    m = STABLE.fullmatch(tag)
    return tuple(map(int, m.groups())) if m else None


def choose(theirs, ours, by_hand=False):
    stable = {number(r["tag"]): r["tag"] for r in theirs
              if number(r["tag"]) and not r["pre"] and not r["draft"]}
    if not stable:
        raise SystemExit("No stable Hermes releases found")
    newest = max(stable)
    if by_hand:
        return stable[newest], "latest stable version"
    done = [number(r["tag"].removesuffix("-intel")) for r in ours if not r["draft"]]
    done = [n for n in done if n]
    if not done:
        return "", "nothing published yet, so the first build has to be started by hand"
    if newest <= max(done):
        return "", f"{stable[newest]} is already published"
    return stable[newest], "new stable version"


def main():
    wanted = os.environ.get("WANTED", "").strip()
    if wanted:
        if not number(wanted):
            raise SystemExit(f"{wanted!r} is not a stable version such as v1.1.2")
        tag, why = wanted, "asked for by hand"
    else:
        by_hand = os.environ.get("EVENT") == "workflow_dispatch"
        ours = [] if by_hand else releases(os.environ["GITHUB_REPOSITORY"])
        tag, why = choose(releases(UPSTREAM), ours, by_hand)
    print(f"Build: {tag or 'nothing'} ({why})")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"tag={tag}\n")


if __name__ == "__main__":
    sys.exit(main())
