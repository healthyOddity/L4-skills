from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    sample_csv = root / "sample_data" / "sample_run.csv"
    output_dir = root / "analysis_output" / "sample_run"
    subprocess.run([sys.executable, str(root / "generate_sample_data.py"), "--output", str(sample_csv)], check=True)
    subprocess.run([sys.executable, str(root / "analyze_run.py"), "--input", str(sample_csv), "--output", str(output_dir)], check=True)
    print(f"Demo completed. Output: {output_dir}")


if __name__ == "__main__":
    main()
