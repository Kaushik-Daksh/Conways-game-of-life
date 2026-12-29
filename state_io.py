"""Export and import complete Conway's Game of Life simulation states.

Pure Python (no pygame dependency) so serialization and validation are easy to
test and inspect. Exported files use a versioned JSON format::

    {
      "format": "conway-simulation-state",
      "version": 1,
      "generation": 42,
      "peak": 120,
      "rules": "B3/S23",
      "cells": [[0, 1], [1, 2], [2, 0], [2, 1], [2, 2]]
    }
"""

import json
import os
from pathlib import Path

from simulation import DEFAULT_RULES, format_rules, parse_rules

STATE_FORMAT = "conway-simulation-state"
STATE_VERSION = 1
DEFAULT_STATE_PATH = Path("simulation_state.json")


class StateIOError(ValueError):
    """Raised when a simulation state file cannot be read, written, or parsed."""


def _is_strict_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_rules(rules):
    """Validate and parse a rule string, raising StateIOError on any failure."""
    if not isinstance(rules, str):
        raise StateIOError(
            f"'rules' must be a string like {DEFAULT_RULES}, "
            f"got {type(rules).__name__}"
        )
    try:
        return parse_rules(rules)
    except (ValueError, TypeError) as exc:
        raise StateIOError(f"Invalid 'rules' value: {exc}") from exc


def _validate_path(path, action):
    """Validate a file path before constructing a Path object."""
    if not isinstance(path, (str, os.PathLike)):
        raise StateIOError(f"{action} file path must be a non-empty string or Path")
    raw = os.fspath(path)
    if not isinstance(raw, str) or not raw.strip():
        raise StateIOError(f"{action} file path cannot be empty")
    return Path(raw)


def serialize_state(alive_cells, generation, *, peak=None, rules=DEFAULT_RULES):
    """Build a JSON-serializable dict representing a simulation state."""
    if not _is_strict_int(generation) or generation < 0:
        raise StateIOError("Generation must be a non-negative integer")

    birth, survival = _validate_rules(rules)
    canonical_rules = format_rules(birth, survival)

    normalized_cells = []
    for cell in alive_cells:
        if (
            not isinstance(cell, (tuple, list))
            or len(cell) != 2
            or not _is_strict_int(cell[0])
            or not _is_strict_int(cell[1])
        ):
            raise StateIOError(f"Invalid cell coordinate: {cell!r}")
        normalized_cells.append([cell[0], cell[1]])

    normalized_cells.sort()
    resolved_peak = len(normalized_cells) if peak is None else peak
    if not _is_strict_int(resolved_peak) or resolved_peak < 0:
        raise StateIOError("Peak population must be a non-negative integer")
    resolved_peak = max(resolved_peak, len(normalized_cells))

    return {
        "format": STATE_FORMAT,
        "version": STATE_VERSION,
        "generation": generation,
        "peak": resolved_peak,
        "rules": canonical_rules,
        "cells": normalized_cells,
    }


def deserialize_state(data):
    """Validate parsed JSON data and return a simulation state dictionary.

    Returns a dict with keys: ``alive_cells`` (set of (row, col) ints),
    ``generation`` (int), ``peak`` (int), ``birth`` (frozenset),
    ``survival`` (frozenset), and ``rules`` (canonical rule string).
    Raises ``StateIOError`` on invalid or incompatible payloads.
    """
    if not isinstance(data, dict):
        raise StateIOError("State file must contain a JSON object")

    fmt = data.get("format")
    if fmt != STATE_FORMAT:
        raise StateIOError(
            f"Unsupported state format {fmt!r}; expected {STATE_FORMAT!r}"
        )

    version = data.get("version")
    if not _is_strict_int(version) or version != STATE_VERSION:
        raise StateIOError(
            f"Unsupported state version {version!r}; expected {STATE_VERSION}"
        )

    if "generation" not in data:
        raise StateIOError("Missing required field: 'generation'")
    generation = data["generation"]
    if not _is_strict_int(generation) or generation < 0:
        raise StateIOError("'generation' must be a non-negative integer")

    if "cells" not in data or not isinstance(data["cells"], list):
        raise StateIOError("Missing or invalid 'cells' list")

    alive_cells = set()
    for entry in data["cells"]:
        if (
            not isinstance(entry, list)
            or len(entry) != 2
            or not _is_strict_int(entry[0])
            or not _is_strict_int(entry[1])
        ):
            raise StateIOError(
                f"Each cell must be a [row, col] integer pair, got {entry!r}"
            )
        alive_cells.add((entry[0], entry[1]))

    raw_peak = data.get("peak")
    if raw_peak is None:
        peak = len(alive_cells)
    elif _is_strict_int(raw_peak) and raw_peak >= 0:
        peak = max(raw_peak, len(alive_cells))
    else:
        raise StateIOError("'peak' must be a non-negative integer")

    if "rules" in data:
        birth, survival = _validate_rules(data["rules"])
    else:
        birth, survival = _validate_rules(DEFAULT_RULES)

    return {
        "alive_cells": alive_cells,
        "generation": generation,
        "peak": peak,
        "birth": birth,
        "survival": survival,
        "rules": format_rules(birth, survival),
    }


def export_state(path, alive_cells, generation, *, peak=None, rules=DEFAULT_RULES):
    """Write the current simulation state to a JSON file at ``path``."""
    target = _validate_path(path, "Export")

    payload = serialize_state(alive_cells, generation, peak=peak, rules=rules)
    try:
        if target.parent and str(target.parent) not in ("", "."):
            target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        raise StateIOError(f"Could not write state file {target}: {exc}") from exc
    return target


def import_state(path):
    """Read and validate a simulation state from a JSON file at ``path``."""
    target = _validate_path(path, "Import")

    try:
        raw_text = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise StateIOError(f"Could not read state file {target}: {exc}") from exc

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise StateIOError(f"State file is not valid JSON: {exc.msg}") from exc

    return deserialize_state(data)
