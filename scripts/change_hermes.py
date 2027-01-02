"""The only changes made to the Hermes code before it is built.

1. Leave out Bitwarden's `bws` tool. Its licence does not allow redistribution. Hermes
   downloads it from Bitwarden if someone turns that feature on.
2. Keep settings between versions. Hermes gives a build that isn't an official release a red
   icon, a number and a new settings folder each time. The red icon and the number on it stay.
   The number is the Hermes commit that was built, not the commit made below. The app, settings
   folder and command names end in "Intel" instead of the number, so settings survive an update
   and an official install is left alone. Hermes also ties its Python packages to where the app
   is, so a name that changed each time would leave about 1 GB behind on every update. In-app
   updates stay off.
3. Show the right version. Hermes doesn't always update the version in its code for a release,
   and a build like this one uses that number. It is set to the release version in TAG.

The build needs a clean checkout, so the changes are committed in the temporary copy.
If Hermes changes any of these lines, this stops the build instead of guessing.
"""
import os
import pathlib
import re
import subprocess
import sys

IDENTITY = "apps/desktop/product-identity.cjs"
repo = pathlib.Path(sys.argv[1])
version = os.environ["TAG"].removeprefix("v")
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    raise SystemExit(f"{os.environ['TAG']!r} is not a stable version such as v1.1.2")
hermes_commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                               check=True, capture_output=True, text=True).stdout.strip()
CHANGES = [
    ("scripts/bundles/native.py",
     "_FIRST_USE_TOOLS = frozenset({\n",
     "_FIRST_USE_TOOLS = frozenset({\n    \"bws\",\n"),
    (IDENTITY,
     "const displayName = buildCommit\n  ? `${name.display} ${buildCommit}`\n",
     "const displayName = buildCommit\n  ? `${name.display} Intel`\n"),
    (IDENTITY,
     "const kebabSuffix = buildCommit ? `-${buildCommit}` :",
     "const kebabSuffix = buildCommit ? '-intel' :"),
    (IDENTITY,
     "const pascalSuffix = buildCommit ? `Commit${buildCommit}` :",
     "const pascalSuffix = buildCommit ? 'Intel' :"),
    ("scripts/generate_icons.py",
     'return art, IconArt(source, colors=("#e34850", "#4a1117"), commit=commit)',
     f'return art, IconArt(source, colors=("#e34850", "#4a1117"), commit="{hermes_commit}")'),
]

for name, old, new in CHANGES:
    path = repo / name
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"Hermes changed {name}. Update change_hermes.py before building.")
    path.write_text(text.replace(old, new), encoding="utf-8")

# The two files have to agree, or the lock file counts as out of date.
for name, start in (("pyproject.toml", r'^\[project\]\nname = "hermes-agent"\n'),
                    ("uv.lock", r'^name = "hermes-agent"\n')):
    path = repo / name
    text, count = re.subn(start + r'version = "[^"\n]+"$',
                          lambda m: re.sub(r'version = "[^"]+"$', f'version = "{version}"', m[0]),
                          path.read_text(encoding="utf-8"), flags=re.M)
    if count != 1:
        raise SystemExit(f"Hermes changed {name}. Update change_hermes.py before building.")
    path.write_text(text, encoding="utf-8")
subprocess.run(["git", "-C", str(repo), "-c", "user.name=intel-build",
                "-c", "user.email=intel-build@localhost", "commit", "-qam",
                "Changes for the unofficial Intel Mac build"], check=True)
print("Hermes is ready to build")
