#!/usr/bin/env python3
"""Package a native-mixin Horizon mod by hand.

cargo horizon-mod build refuses source-only mods that declare [[native.mixin]]
rows ("not yet supported by direct build"), so the pack step assembles the
.hmod itself: manifest, Cargo files, docs, LICENSE*, plus everything under
src/ and assets/. Same layout the SDK packager emits for plain mods.
"""
import os
import tomllib
import zipfile

TOP = ("horizon-mod.toml", "Cargo.toml", "Cargo.lock", "README.md")
m = tomllib.load(open("horizon-mod.toml", "rb"))
out_name = f"{m['id'].replace('-', '_')}-{m['version']}.hmod"
os.makedirs("target/horizon-mod", exist_ok=True)
out = os.path.join("target/horizon-mod", out_name)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in sorted(os.listdir(".")):
        full = os.path.join(".", name)
        if os.path.isfile(full) and (
            name in TOP or name.startswith(("LICENSE", "COPYING", "NOTICE"))
        ):
            z.write(full, name)
    for base in ("src", "assets"):
        if not os.path.isdir(base):
            continue
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "target"]
            for f in sorted(files):
                rel = os.path.join(root, f)
                z.write(rel, rel)
print("packed", out)
