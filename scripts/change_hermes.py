"""The only changes made to the Hermes code before it is built.

1. Leave out Bitwarden's `bws` tool. Its licence does not allow redistribution. Hermes
   downloads it from Bitwarden if someone turns that feature on.
2. Use one name for every build. Hermes gives a build that isn't an official release a red
   icon, a number and a new settings folder each time. The red icon stays, because it shows
   that this isn't the official app. The number goes, and the settings folder and command
   name end in "Intel", so settings survive an update and an official install is left
   alone. In-app updates stay off.

The build needs a clean checkout, so the changes are committed in the temporary copy.
If Hermes changes any of these lines, this stops the build instead of guessing.
"""
import pathlib
import subprocess
import sys

IDENTITY = "apps/desktop/product-identity.cjs"
CHANGES = [
    ("scripts/bundles/native.py",
     "_FIRST_USE_TOOLS = frozenset({\n",
     "_FIRST_USE_TOOLS = frozenset({\n    \"bws\",\n"),
    (IDENTITY,
     "const displayName = buildCommit\n  ? `${name.display} ${buildCommit}`\n",
     "const displayName = buildCommit\n  ? name.display\n"),
    (IDENTITY,
     "const kebabSuffix = buildCommit ? `-${buildCommit}` :",
     "const kebabSuffix = buildCommit ? '-intel' :"),
    (IDENTITY,
     "const pascalSuffix = buildCommit ? `Commit${buildCommit}` :",
     "const pascalSuffix = buildCommit ? 'Intel' :"),
    ("scripts/generate_icons.py",
     'return art, IconArt(source, colors=("#e34850", "#4a1117"), commit=commit)',
     'return art, IconArt(source, colors=("#e34850", "#4a1117"))'),
]

repo = pathlib.Path(sys.argv[1])
for name, old, new in CHANGES:
    path = repo / name
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"Hermes changed {name}. Update change_hermes.py before building.")
    path.write_text(text.replace(old, new), encoding="utf-8")
subprocess.run(["git", "-C", str(repo), "-c", "user.name=intel-build",
                "-c", "user.email=intel-build@localhost", "commit", "-qam",
                "Changes for the unofficial Intel Mac build"], check=True)
print("Hermes is ready to build")
