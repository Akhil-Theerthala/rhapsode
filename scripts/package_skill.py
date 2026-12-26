"""Build installable .skill archives for each published skill."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    root = Path(__file__).resolve().parents[1]
    output_dir = root / "dist"
    output_dir.mkdir(exist_ok=True)
    legacy = output_dir / "clear-guide-writing.skill"
    if legacy.is_file():
        backup = legacy.with_suffix(".skill.bak")
        if backup.exists() or backup.is_symlink():
            raise SystemExit(f"Move {legacy} out of dist before packaging. Backup already exists: {backup}")
        legacy.rename(backup)
    for name in ("episteme", "rhapsode", "mimesis", "epos", "parable", "lexis", "akroasis"):
        skill = root / "skills" / name
        output = output_dir / f"{name}.skill"
        files = [
            path
            for path in sorted(skill.rglob("*"))
            if path.is_file()
            and ".git" not in path.relative_to(skill).parts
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
