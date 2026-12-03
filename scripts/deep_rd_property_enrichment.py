"""
Safe wrapper that enforces Rule 1 (Django Backend), Rule 2 (100% Pure eAuctionsIndia Catalog, Zero Hecta),
and Rule 3 (Strict Real-Photos-Only Readiness Gate: zero Notice/Plan/Map templates on website).
"""
import subprocess
import sys
from pathlib import Path

if __name__ == '__main__':
    script = Path(__file__).resolve().parent / 'enforce_strict_real_photos_only.py'
    subprocess.run([sys.executable, str(script)], check=True)
