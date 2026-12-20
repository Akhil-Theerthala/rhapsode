"""Build the installable skill without the archives, evaluations, or study data."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    root = Path(__file__).resolve().parents[2]
    skill = root / "skills" / "rhapsode"
    output = root / "dist" / "rhapsode.skill"
    files = [
        skill / "SKILL.md",
        *sorted((skill / "references").glob("*.md")),
        skill / "assets/lesson-plan.md",
    ]
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path("rhapsode") / path.relative_to(skill))
    print(output)


if __name__ == "__main__":
    main()
