"""Reject dynamic third-party libraries and CRT imports, including delay loads."""

import re
import subprocess
import sys

output = subprocess.check_output(["dumpbin.exe", "/nologo", "/dependents", sys.argv[1]])
imports = {name.decode().lower() for name in re.findall(rb"(?im)^\s*([-\w.]+\.dll)\s*$", output)}
allowed = {name + ".dll" for name in (
    "advapi32", "bcrypt", "crypt32", "dnsapi", "iphlpapi", "kernel32",
    "normaliz", "ntdll", "ole32", "rpcrt4", "secur32", "shell32",
    "user32", "version", "winmm", "wldap32", "ws2_32",
)}
print("Imported DLLs:", ", ".join(sorted(imports)))
if "kernel32.dll" not in imports or imports - allowed:
    raise SystemExit(f"Unexpected imports or missing PE dependencies: {imports - allowed}")
