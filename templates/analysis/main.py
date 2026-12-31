"""The analysis. Run this file to make the outputs."""

from pathlib import Path

OUTPUT = Path(__file__).parent / "output"

if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "result.txt").write_text("An output of the analysis.\n")
