"""Map the checked upstream staging tree to the native Windows layout."""

import sys
from pathlib import Path
from shutil import copy2, copytree

source, dest = map(Path, sys.argv[1:])
payload = source / "mingw64"
helpers = payload / "libexec/git-core"
commands = dest / "cmd"
core = dest / "core"
commands.mkdir(parents=True)
core.mkdir()
copytree(source / "etc", dest / "etc")
copytree(payload / "share/git-core/templates", dest / "etc/templates")
copytree(payload / "share/perl5", core / "perl5")
for name in ("COPYING.txt", "Source.txt"):
    copy2(source / name, dest / name)
for exe in (payload / "bin").glob("*.exe"):
    copy2(exe, commands / exe.name)

# Keep dashed server entry points accessible to SSH. Git also adds cmd
# to PATH when it is launched from outside the installation.
servers = {"git-upload-pack.exe", "git-receive-pack.exe", "git-upload-archive.exe"}
for item in helpers.iterdir():
    if item.is_dir():
        copytree(item, core / item.name)
    elif item.name in servers:
        copy2(item, commands / item.name)
    elif (commands / item.name).exists():
        if item.read_bytes() != (commands / item.name).read_bytes():
            raise ValueError(f"Conflicting command: {item.name}")
    elif item.suffix == ".perl":
        # Install the extensionless command once, without the CI Perl shim.
        if item.read_bytes() != item.with_suffix("").read_bytes():
            raise ValueError(f"Conflicting Perl command: {item.name}")
        script = item.read_bytes().split(b"\n", 1)[1]
        start = script.index(b"use lib (split(")
        end = script.index(b";", start) + 1
        header = b'use FindBin;\nuse lib ($ENV{GITPERLLIB} || "$FindBin::Bin/perl5");'
        (core / item.stem).write_bytes(b"#!/usr/bin/perl\n" + script[:start] + header + script[end:])
    elif not item.with_suffix(".perl").exists():
        copy2(item, core / item.name)
