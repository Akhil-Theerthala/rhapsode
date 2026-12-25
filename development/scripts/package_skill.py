"""Build installable skills without the archives, evaluations, or study data."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    root = Path(__file__).resolve().parents[2]
    output_dir = root / "dist"
    output_dir.mkdir(exist_ok=True)
    for name in ("rhapsode", "parable", "mimesis", "clear-guide-writing"):
        skill = root / "skills" / name
        output = output_dir / f"{name}.skill"
        files = [
            path
            for path in sorted(skill.rglob("*"))
            if path.is_file()
            and "__pycache__" not in path.parts
            and path.suffix != ".pyc"
            and path.name != ".DS_Store"
        ]
        with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, Path(name) / path.relative_to(skill))
        print(output)


if __name__ == "__main__":
    main()
