"""CLI wrapper for idempotent RT-001..RT-008 synthetic seed."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from app.seed_demo import seed_demo
if __name__ == "__main__":
    r = seed_demo()
    print(r)
