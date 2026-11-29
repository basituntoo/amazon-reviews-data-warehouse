
import subprocess
import sys
from pathlib import Path

# Find the project folder automatically.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# ETL scripts in execution order.
PIPELINE_STEPS = [
    ("BRONZE: Raw data ingestion", "scripts/bronze/load_bronze.py"),
    ("SILVER: Data cleaning and transformation", "scripts/silver/build_silver.py"),
    ("GOLD: Dimensional warehouse loading", "scripts/gold/build_gold.py"),
]


def run_step(step_name, script_path):
    full_path = PROJECT_ROOT / script_path

    print(f"\n{'=' * 60}")
    print(f"STARTING: {step_name}")
    print(f"{'=' * 60}")

    if not full_path.exists():
        raise FileNotFoundError(f"Script not found: {full_path}")

    subprocess.run(
        [sys.executable, str(full_path)],
        cwd=PROJECT_ROOT,
        check=True,
    )

    print(f"COMPLETED: {step_name}")


def main():
    print("AMAZON REVIEWS DATA WAREHOUSE PIPELINE")
    print("Execution order: Bronze -> Silver -> Gold")

    try:
        for step_name, script_path in PIPELINE_STEPS:
            run_step(step_name, script_path)

        print("\n" + "=" * 60)
        print("ENTIRE PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    except subprocess.CalledProcessError as error:
        print(f"\nPIPELINE FAILED. Exit code: {error.returncode}")
        sys.exit(error.returncode)

    except Exception as error:
        print(f"\nPIPELINE FAILED: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
