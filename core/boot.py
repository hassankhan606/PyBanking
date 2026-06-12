"""core/boot.py — Startup, dependency check, first-run setup."""

import sys, os, importlib

REQUIRED = [
    ("rich",        "rich"),
    ("requests",    "requests"),
    ("matplotlib",  "matplotlib"),
    ("pandas",      "pandas"),
]

class Boot:
    def __init__(self):
        self._install_missing()

    def _install_missing(self):
        import subprocess
        missing = []
        for mod, pkg in REQUIRED:
            try:
                importlib.import_module(mod)
            except ImportError:
                missing.append(pkg)
        if missing:
            print(f"Installing: {', '.join(missing)} ...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", *missing, "-q"])

    def run(self):
        from core.app import App
        App().start()
