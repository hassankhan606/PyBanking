#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║        P Y - B A N K  •  Digital Finance System  v1.0      ║
║        Personal Banking · Portfolio · Analytics             ║
╚══════════════════════════════════════════════════════════════╝
"""
import sys, os
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from core.boot import Boot

if __name__ == "__main__":
    Boot().run()
