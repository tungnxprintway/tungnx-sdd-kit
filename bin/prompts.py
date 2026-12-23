"""Terminal prompts: pick one, pick many, type text. Standard library only."""

import os
import select as io_select
import shutil
import sys
import termios
import tty
from collections.abc import Sequence
from typing import NamedTuple

CYAN, GREEN, DIM, RESET = "\x1b[36m", "\x1b[32m", "\x1b[2m", "\x1b[0m"
WINDOW = 12


class Option(NamedTuple):
    value: str
    label: str
    hint: str = ""


def interactive() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty()


def _read_key(fd: int) -> str:
    byte = os.read(fd, 1)
    if byte == b"\x1b" and io_select.select([fd], [], [], 0.05)[0]:
        return {b"[A": "up", b"OA": "up", b"[B": "down", b"OB": "down"}.get(os.read(fd, 2), "")
    if byte in (b"", b"\x04"):
        raise EOFError
    return {b"\r": "enter", b"\n": "enter", b" ": "space", b"k": "up", b"j": "down", b"a": "all"}.get(byte, "")


def _fit(text: str) -> str:
    width = shutil.get_terminal_size().columns - 1
    return text if len(text) <= width else text[: width - 1] + "…"


def _menu(title: str, options: Sequence[Option], cursor: int, checked: set[str] | None, minimum: int) -> list[str]:
    many = checked is not None
    help_text = "↑↓ di chuyển · Space chọn · a tất cả · Enter xong" if many else "↑↓ di chuyển · Enter chọn"
    print(f"{CYAN}◆{RESET} {title}\n  {DIM}{help_text}{RESET}")
    fd, drawn, warning = sys.stdin.fileno(), 0, ""
    saved = termios.tcgetattr(fd)
    tty.setcbreak(fd)
    sys.stdout.write("\x1b[?25l")
    try:
        while True:
            top = max(0, min(cursor - WINDOW // 2, len(options) - WINDOW))
            lines = []
            for index, option in enumerate(options[top : top + WINDOW], top):
                mark = ("◼ " if option.value in checked else "◻ ") if many else ""
                text = _fit(f"  {'›' if index == cursor else ' '} {mark}{option.label}   {option.hint}".rstrip())
                split = len(text) - len(option.hint) if option.hint and text.endswith(option.hint) else len(text)
                color = CYAN if index == cursor else ""
                lines.append(f"{color}{text[:split]}{RESET}{DIM}{text[split:]}{RESET}")
            if len(options) > WINDOW:
                lines.append(f"    {DIM}{cursor + 1}/{len(options)}{RESET}")
            lines.append(f"  {warning}")
            sys.stdout.write((f"\x1b[{drawn}A" if drawn else "") + "".join(f"\r\x1b[2K{line}\n" for line in lines))
            sys.stdout.flush()
            drawn, warning = len(lines), ""

            key = _read_key(fd)
            if key in ("up", "down"):
                cursor = (cursor + (1 if key == "down" else -1)) % len(options)
            elif many and key == "space":
                checked ^= {options[cursor].value}
            elif many and key == "all":
                everything = {option.value for option in options}
                checked = set() if checked == everything else everything
            elif key == "enter":
                chosen = [o for o in options if o.value in checked] if many else [options[cursor]]
                if len(chosen) >= minimum:
                    break
                warning = f"Chọn ít nhất {minimum}: bấm Space để đánh dấu."
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()
    sys.stdout.write(f"\x1b[{drawn + 2}A\x1b[J")
    print(f"{GREEN}◇{RESET} {title}\n  {DIM}{', '.join(o.label for o in chosen) or 'không'}{RESET}\n")
    return [option.value for option in chosen]


def select(title: str, options: Sequence[Option], default: str = "") -> str:
    cursor = next((i for i, option in enumerate(options) if option.value == default), 0)
    return _menu(title, options, cursor, None, 1)[0]


def multiselect(title: str, options: Sequence[Option], checked: set[str], minimum: int = 0) -> list[str]:
    return _menu(title, options, 0, set(checked), minimum)


def confirm(title: str, default: bool) -> bool:
    return select(title, [Option("yes", "Có"), Option("no", "Không")], "yes" if default else "no") == "yes"


def text(title: str, default: str = "") -> str:
    suffix = f" {DIM}(Enter = {default}){RESET}" if default else ""
    answer = input(f"{CYAN}◆{RESET} {title}{suffix}\n  › ").strip()
    print()
    return answer or default
