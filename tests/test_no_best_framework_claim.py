from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_PATHS = [
    ROOT / "README.md",
    ROOT / "VALIDATION_REPORT.md",
    *sorted((ROOT / "docs").glob("*.md")),
]

FORBIDDEN_PHRASES = [
    "best framework",
    "best agent framework",
    "overall winner",
    "universal winner",
    "universally superior",
    "one framework to rule",
]


def test_markdown_avoids_universal_winner_claims() -> None:
    for path in TEXT_PATHS:
        text = path.read_text(encoding="utf-8").casefold()
        for phrase in FORBIDDEN_PHRASES:
            assert phrase not in text, f"{path} contains forbidden phrase: {phrase}"
