"""Run generate-data, EXPLAIN, concurrency, fragments, backup, and Mongo seed."""
from __future__ import annotations

import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    for name in (
        "09_generate_data.py",
        "11_explain_compare.py",
        "12_concurrency_demo.py",
        "13_load_campus_fragments.py",
        "14_backup_restore.py",
        "15_mongo_seed.py",
    ):
        print(f"=== {name} ===")
        runpy.run_path(str(HERE / name), run_name="__main__")


if __name__ == "__main__":
    main()
