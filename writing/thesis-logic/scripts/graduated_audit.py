#!/usr/bin/env python3
"""Compatibility entrypoint for the former Graduated Skills command."""
from graduate_audit import *  # noqa: F401,F403 - preserve existing import users
from graduate_audit import main

if __name__ == "__main__":
    raise SystemExit(main())
