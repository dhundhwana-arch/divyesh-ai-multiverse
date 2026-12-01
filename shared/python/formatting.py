"""Terminal formatting helpers with zero external dependencies (Termux-friendly)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def format_banner(title: str, subtitle: str | None = None, width: int = 72) -> str:
    """Render a clean ASCII banner suitable for standard terminals and Termux."""
    border = "=" * width
    lines = [border, title.center(width)]
    if subtitle:
        lines.append(subtitle.center(width))
    lines.append(border)
    return "\n".join(lines)


def format_section(heading: str, width: int = 72) -> str:
    """Render a clear section header separating computation from explanation."""
    rule = "-" * min(len(heading), width)
    return f"\n{heading}\n{rule}"


def format_key_value_table(rows: Mapping[str, Any]) -> str:
    """Format a mapping as aligned key-value lines."""
    if not rows:
        return "(none)"
    max_key = max(len(str(k)) for k in rows)
    return "\n".join(f"  {str(k).ljust(max_key)} : {v}" for k, v in rows.items())
