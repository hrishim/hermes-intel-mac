"""Put the zip, checksum, licences and release notes in one folder."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys

hermes, out = map(pathlib.Path, sys.argv[1:3])
tag, commit = os.environ["TAG"], os.environ["COMMIT"]
out.mkdir(parents=True)

[built] = (hermes / "apps/desktop/release").glob("*-mac-x64.zip")
name = f"Hermes-Desktop-{tag}-intel-mac-unofficial.zip"
shutil.copyfile(built, out / name)
with open(out / name, "rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") \
        else hashlib.sha256(f.read()).hexdigest()
(out / f"{name}.sha256").write_text(f"{digest}  {name}\n")
shutil.copyfile(hermes / "LICENSE", out / "HERMES-LICENSE.txt")

url = json.loads((hermes / "pm/lock.json").read_text())["packages"]["ffmpeg"]["artifacts"]["darwin-x64"]["url"]
version = re.search(r"_(\d+(?:\.\d+)+)/", url)
if not version:
    raise SystemExit(f"Could not read the ffmpeg version from {url}")
source = f"https://ffmpeg.org/releases/ffmpeg-{version[1]}.tar.xz"
here = pathlib.Path(__file__).resolve().parent.parent
(out / "FFMPEG-LICENSE.txt").write_text(
    f"The app includes ffmpeg {version[1]}, which is under the GNU GPL version 3 or later.\n"
    f"Program: {url}\nSource code: {source}\n"
    "It is built with x264 (https://code.videolan.org/videolan/x264) and\n"
    "x265 (https://bitbucket.org/multicoreware/x265_git).\n\n"
    + (here / "licenses/GPL-3.0.txt").read_text())

(out / "release_notes.md").write_text(f"""This is an unofficial Intel Mac build of Hermes Desktop {tag}. It is not made or supported by Nous Research.

Built from [this Hermes commit](https://github.com/NousResearch/hermes-agent/tree/{commit}) with [three small changes](https://github.com/{os.environ.get("GITHUB_REPOSITORY", "")}#what-is-different).

The app is not signed, so macOS will block it the first time. The [README](https://github.com/{os.environ.get("GITHUB_REPOSITORY", "")}#installing) explains how to open it. It needs macOS 13 or later and does not update itself.

SHA-256 `{digest}`

ffmpeg {version[1]} is included under the GPL. Its [source code is here]({source}).
""")
print("\n".join(sorted(p.name for p in out.iterdir())))
