"""app_kander643.py - Project script.
Using ETVL pipeline to analyze a text file."""

from pathlib import Path
from typing import Any


# === DEFINE ETL STEP FUNCTIONS ===
# === E = Extract, T = Transform, V = Verify, L = Load ===


def extract_lines(*, file_path: Path) -> list[str]:
    """E: Read a text file into a list of lines."""
    if not file_path.exists():
        raise FileNotFoundError(f"Missing input file: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        return f.readlines()


def transform_text_stats(*, lines: list[str]) -> dict[str, int]:
    """T: Compute text statistics to verify student meets CER requirements."""
    line_count = len(lines)
    word_count = sum(len(line.split()) for line in lines)
    char_count = sum(len(line) for line in lines)
    empty_lines = sum(1 for line in lines if not line.strip())

    return {
        "lines": line_count,
        "words": word_count,
        "chars": char_count,
        "empty_lines": empty_lines,
    }


def verify_summary(*, summary: dict[str, int]) -> None:
    """V: Verify summary has expected keys and non negative values."""
    required_keys = {"lines", "words", "chars", "empty_lines"}

    missing = required_keys - summary.keys()
    if missing:
        raise KeyError(f"Missing summary keys: {missing}")

    for key, value in summary.items():
        if value < 0:
            raise ValueError(f"{key} must be non-negative")

    if summary["empty_lines"] > summary["lines"]:
        raise ValueError("Empty lines cannot exceed total lines")


def load_summary_report(*, summary: dict[str, int], out_path: Path) -> None:
    """L: Write summary to a text file."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with out_path.open("w", encoding="utf-8") as f:
        f.write("Text File Summary\n")
        f.write("-" * 20 + "\n")
        f.write(f"Lines: {summary['lines']}\n")
        f.write(f"Words: {summary['words']}\n")
        f.write(f"Characters: {summary['chars']}\n")
        f.write(f"Empty Lines: {summary['empty_lines']}\n")


# === DEFINE THE FULL PIPELINE FUNCTION ===


def run_text_pipeline(*, raw_dir: Path, processed_dir: Path, logger: Any) -> None:
    """Run the full ETVL pipeline."""
    logger.info("TXT: START")

    input_file = raw_dir / "physics_CER.txt"
    output_file = processed_dir / "txt_summary.txt"

    logger.info("Input file: %s", input_file)
    logger.info("Output file: %s", output_file)

    # E
    lines = extract_lines(file_path=input_file)

    # T
    summary = transform_text_stats(lines=lines)

    # V
    verify_summary(summary=summary)

    # L
    load_summary_report(summary=summary, out_path=output_file)

    logger.info("TXT: wrote %s", output_file)
    logger.info("TXT: END")
