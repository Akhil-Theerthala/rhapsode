"""Build the installable skill without the archives, evaluations, or study data."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    root = Path(__file__).resolve().parents[2]
    output = root / "dist" / "rhapsode.skill"
    files = [
        root / "SKILL.md",
        *sorted((root / "references").glob("*.md")),
        root / "assets/lesson-plan.md",
    ]
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path("rhapsode") / path.relative_to(root))
    print(output)


if __name__ == "__main__":
    main()
