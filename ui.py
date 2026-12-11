import os
import textwrap

WIDTH = 64
LINE_CHAR = "═"   
BANNER = r"""
  ____      _        _   ____        _   
 / ___|__ _| |_ __ _| |_| __ )  ___ | |_ 
| |   / _` | __/ _` | __|  _ \ / _ \| __|
| |__| (_| | || (_| | |_| |_) | (_) | |_ 
 \____\__,_|\__\__,_|\__|____/ \___/ \__|
"""


def paint(text, *styles):
    """Maintaned so that the old code continues the work, but the appearance did not give the color."""
    return str(text)


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    for row in BANNER.strip("\n").split("\n"):
        print(row)


def divider():
    print(LINE_CHAR * WIDTH)


def header(title, subtitle=""):
    divider()
    print(title)
    if subtitle:
        print(subtitle)
    divider()


def screen(title, subtitle=""):
    """Bersihkan layar lalu tampilkan nama app + header halaman."""
    clear_screen()
    print("◆ Catatbot")
    header(title, subtitle)
    print()


def trunc(text, width):
    text = str(text).replace("\n", " ")
    return text if len(text) <= width else text[:width - 1] + "…"


def card(title, items, bullet="• "):
    inner = WIDTH - 4
    print("┌" + "─" * (WIDTH - 2) + "┐")
    print("│ " + trunc(title, inner).ljust(inner) + " │")
    for item in items:
        lines = textwrap.wrap(bullet + str(item), inner, subsequent_indent=" " * len(bullet)) or [""]
        for ln in lines:
            print("│ " + ln.ljust(inner) + " │")
    print("└" + "─" * (WIDTH - 2) + "┘")


def _cell(c, w):
    text = c[0] if isinstance(c, tuple) else c
    return trunc(text, w).ljust(w)


def table(headers, rows, widths):
    """rows: list of list. Sel boleh berupa (teks, warna), warnanya diabaikan."""
    def edge(l, m, r):
        return l + m.join("─" * (w + 2) for w in widths) + r

    print(edge("┌", "┬", "┐"))
    print("│" + "│".join(" " + _cell(h, w) + " " for h, w in zip(headers, widths)) + "│")
    print(edge("├", "┼", "┤"))
    if not rows:
        total = sum(w + 2 for w in widths) + len(widths) - 1
        print("│" + "No data".ljust(total) + "│")
    for row in rows:
        print("│" + "│".join(" " + _cell(c, w) + " " for c, w in zip(row, widths)) + "│")
    print(edge("└", "┴", "┘"))


def stat_cards(items, w=24):
    """items: list of (label, value). Kartu statistik berdampingan."""
    print(" ".join("┌" + "─" * (w - 2) + "┐" for _ in items))
    print(" ".join("│" + trunc(" " + l, w - 2).ljust(w - 2) + "│" for l, v in items))
    print(" ".join("│" + trunc(" " + str(v), w - 2).ljust(w - 2) + "│" for l, v in items))
    print(" ".join("└" + "─" * (w - 2) + "┘" for _ in items))


def progress_bar(current, total, width=30):
    ratio = 0 if total <= 0 else min(current / total, 1)
    n = int(ratio * width)
    return "█" * n + "░" * (width - n)


def menu_item(key, label, desc=""):
    print(f"[{key}] {label.ljust(20)} {desc}")


def ask(label, width=18):
    return input(f"{label.ljust(width)}: ").strip()


def confirm(prompt):
    return input(f"\n{prompt} (y/n): ").strip().lower() in ("y", "yes")


def show_success(msg):
    print("\n[OK] " + msg)


def show_error(msg):
    print("\n[!] " + msg)


def show_info(msg):
    print(msg)


def pause(msg="Press Enter to continue..."):
    input("\n" + msg)