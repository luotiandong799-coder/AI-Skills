#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_env.py - print Python version and plotting-stack versions for this interpreter.

Runnable directly (python check_env.py) or invoked by check-env.ps1 for each interpreter found.
Output lines (machine-readable, ASCII only):
    PY|<major.minor.patch>|<bits>
    PKG|<name>|<version or MISSING>
Never installs or writes anything.
"""
import importlib
import sys

PACKAGES = ("numpy", "matplotlib", "PIL", "pandas", "scipy", "seaborn", "openpyxl")


def main():
    print("PY|%d.%d.%d|%d" % (sys.version_info[0], sys.version_info[1], sys.version_info[2],
                               64 if sys.maxsize > 2 ** 32 else 32))
    for m in PACKAGES:
        try:
            mod = importlib.import_module(m)
            ver = getattr(mod, "__version__", "?")
        except Exception:
            ver = "MISSING"
        print("PKG|%s|%s" % (m, ver))
    return 0


if __name__ == "__main__":
    sys.exit(main())