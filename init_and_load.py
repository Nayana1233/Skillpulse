"""
init_and_load.py - Database initialization and demo dataset ingestion.
Run from the skillpulse/ directory:
    python init_and_load.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def main():
    print("=" * 60)
    print("SkillPulse - Database Initialization & Data Loading")
    print("=" * 60)

    print("\n[1/3] Initializing database...")
    from src.database import init_db
    init_db()
    print("[OK] Database initialized.")

    print("\n[2/3] Finding demo dataset...")
    demo_path = Path("data/demo/SkillPulse_Demo.csv")
    root_path = Path("../SkillPulse_Updated_Dataset.csv")

    source = None
    if demo_path.exists():
        source = str(demo_path)
    elif root_path.exists():
        source = str(root_path)

    if not source:
        print("[SKIP] Demo dataset not found.")
        return

    print("[OK] Found: " + source)

    print("\n[3/3] Ingesting dataset...")
    from src.ingest import ingest_file
    result = ingest_file(source)

    if result.get("success"):
        print("[OK] Ingestion complete!")
        print("   Original rows:     " + str(result["original_rows"]))
        print("   Inserted jobs:     " + str(result["inserted_jobs"]))
        print("   Duplicates removed: " + str(result["duplicates_removed"]))
        print("   Skills stored:     " + str(result["skills_inserted"]))
        if result.get("errors"):
            print("   Warnings: " + str(len(result["errors"])) + " non-critical errors")
    else:
        print("[FAIL] Ingestion failed: " + str(result.get("message", "Unknown error")))
        return

    from src.database import get_db_stats
    stats = get_db_stats()
    print("\n[DB] Database Stats:")
    for k, v in stats.items():
        print("   " + k + ": " + str(v))

    print("\n[READY] Launch with: streamlit run app.py")
    print("=" * 60)

if __name__ == "__main__":
    main()
