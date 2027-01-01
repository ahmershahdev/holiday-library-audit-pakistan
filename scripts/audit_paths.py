"""Path checks for audit scripts run from the repository root."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RAW = ROOT / "data" / "raw"
FIGURES = ROOT / "paper" / "figures"
PACKAGES = (ROOT / "data" / "packages", ROOT / "human_check_package",
            ROOT / "recheck_package", ROOT / "recheck_package_rest")


def within(value, *roots):
    """Resolve before checking so an absolute path or a linked parent cannot escape."""
    candidate = Path(value).absolute()
    path = candidate.resolve()
    if path != candidate or any(":" in part for part in path.parts[1:]):
        raise ValueError(f"Expected a direct path without links or traversal: {value}")
    for root in roots:
        if path.is_relative_to(root):
            return path
    raise ValueError(f"Path outside the permitted audit directories: {value}")


def csv_path(value):
    path = within(value, RESULTS, RAW, *PACKAGES)
    if path.suffix.lower() != ".csv":
        raise ValueError(f"Expected a CSV file: {value}")
    return path


def results_dir(value):
    return within(value, RESULTS)


def raw_dir(value):
    return within(value, RAW)


def child(directory, name):
    """Reject linked files and paths embedded in a notice filename."""
    if not name or ":" in name or "\\" in name or Path(name).name != name:
        raise ValueError(f"Invalid filename: {name}")
    target = directory / name
    if target.resolve() != target:
        raise ValueError(f"Linked target: {name}")
    return target
