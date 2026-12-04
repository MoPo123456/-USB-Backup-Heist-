from __future__ import annotations

from pathlib import Path


def validate_sources(sources: list[Path]) -> list[Path]:
    """Resolve and validate selected folders, rejecting duplicates and nesting."""
    if not sources:
        raise ValueError("Select at least one source folder.")

    roots: list[Path] = []
    output_names: set[str] = set()
    for source in sources:
        if source.is_symlink():
            raise ValueError(f"Symbolic-link source is not allowed: {source}")
        root = source.resolve()
        if not root.exists() or not root.is_dir():
            raise ValueError(f"Source is not an existing directory: {source}")
        if root in roots:
            raise ValueError(f"Folder selected more than once: {source}")
        output_name = root.name.casefold()
        if output_name in output_names:
            raise ValueError(
                f"Selected folders share the same name and would collide in the backup: {root.name}"
            )
        for previous in roots:
            if root in previous.parents or previous in root.parents:
                raise ValueError(
                    f"Overlapping source folders are not allowed: {previous} and {root}"
                )
        roots.append(root)
        output_names.add(output_name)
    return roots


def validate_destination(destination: Path, sources: list[Path]) -> Path:
    """Require an existing destination separate from every selected source tree."""
    if destination.is_symlink():
        raise ValueError("Symbolic-link destinations are not allowed.")
    target = destination.resolve()
    if not target.exists() or not target.is_dir():
        raise ValueError("Backup destination must be an existing directory.")

    for source in sources:
        root = source.resolve()
        if target == root or root in target.parents or target in root.parents:
            raise ValueError(
                f"Destination must be separate from the selected source folder: {source}"
            )
    return target
