"""Plain terminal formatting helpers."""

from __future__ import annotations


def h(data: bytes, max_len: int | None = None) -> str:
    text = data.hex()
    if max_len is not None and len(text) > max_len:
        return short_hex(data, max_len // 2, max_len // 2)
    return text


def short_hex(data: bytes, prefix: int = 12, suffix: int = 12) -> str:
    text = data.hex()
    if len(text) <= prefix + suffix + 3:
        return text
    return f"{text[:prefix]}...{text[-suffix:]}"


def print_section(title: str) -> None:
    print()
    print(title)


def print_kv(label: str, value: str) -> None:
    print(f"  {label}: {value}")
