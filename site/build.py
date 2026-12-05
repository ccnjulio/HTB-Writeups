#!/usr/bin/env python3
"""Generate the GitHub Pages site sources from the write-ups.

Source of truth:
  * the machine index tables in the root README.md (date, OS, OSCP-like, key techniques)
  * each write-up at <Difficulty>/<Machine>/README.md (+ images/)

Output (git-ignored): site/.build/
  docs/            Markdown pages for MkDocs (home + one page per machine)
  mkdocs.yml       config that inherits site/mkdocs.yml and adds the navigation

Usage:
  python site/build.py
  mkdocs build -f site/.build/mkdocs.yml        # or: mkdocs serve -f ...
"""
from __future__ import annotations

import html
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import material

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BUILD = SITE / ".build"
DOCS = BUILD / "docs"

DIFFICULTIES = ["Easy", "Medium", "Hard", "Insane"]



@dataclass
class Machine:
    name: str
    difficulty: str
    folder: Path
    date: str
    os: str
    oscp: bool
    techniques: str
    os_detail: str = ""
    ip: str = ""
    attack_path: str = ""
    body: str = field(default="", repr=False)

    @property
    def slug(self) -> str:
        return f"{self.difficulty.lower()}/{self.name.lower()}"


def md_inline(text: str) -> str:
    """Tiny Markdown-inline to HTML converter for card/header text (code + bold)."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return out


def parse_index() -> list[Machine]:
    """Read the machine tables from the root README, grouped by difficulty headings."""
    machines: list[Machine] = []
    difficulty = None
    row = re.compile(
        r"^\|\s*(?P<date>\d{4}-\d{2}-\d{2})\s*\|\s*\[(?P<name>[^\]]+)\]\((?P<path>[^)]+)\)\s*\|"
        r"\s*(?P<os>[^|]*)\|\s*(?P<oscp>[^|]*)\|\s*(?P<tech>[^|]*)\|"
    )
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^###\s+.*?(Easy|Medium|Hard|Insane)\s*$", line)
        if heading:
            difficulty = heading.group(1)
            continue
        m = row.match(line)
        if m and difficulty:
            path = (ROOT / m["path"]).parent
            machines.append(
                Machine(
                    name=m["name"].strip(),
                    difficulty=difficulty,
                    folder=path,
                    date=m["date"],
                    os=m["os"].strip(),
                    oscp=bool(m["oscp"].strip()),
                    techniques=m["tech"].strip(),
                )
            )
    return machines


def parse_writeup(machine: Machine) -> None:
    """Pull the summary table and attack path out of the write-up; keep the rest as body."""
    text = (machine.folder / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    body: list[str] = []
    for line in lines:
        cell = re.match(r"^\|\s*\*\*(OS|Difficulty|IP|Date)\*\*\s*\|\s*(.*?)\s*\|\s*$", line)
        if cell:
            key, value = cell.groups()
            if key == "OS":
                machine.os_detail = value
            elif key == "IP":
                machine.ip = value
            continue
        if re.match(r"^\|\s*\|\s*\|\s*$", line) or re.match(r"^\|-+\|-+\|\s*$", line):
            continue  # header/separator of the summary table
        ap = re.match(r"^>\s*\*\*Attack path:\*\*\s*(.*)$", line)
        if ap:
            machine.attack_path = ap.group(1).strip()
            continue
        if re.match(r"^#\s+", line):
            continue  # H1, replaced by the header card
        if re.match(r"^!\[[^\]]*\]\(images/machine\.(jpg|png)\)\s*$", line):
            continue  # platform screenshot, replaced by the header card
        body.append(line)
    machine.body = re.sub(r"\n{3,}", "\n\n", "\n".join(body)).strip() + "\n"


ICONS = Path(material.__file__).parent / "templates" / ".icons"


def icon(name: str) -> str:
    """Inline SVG from the theme's icon set (shortcodes are not expanded inside raw HTML)."""
    return '<span class="twemoji">' + (ICONS / f"{name}.svg").read_text(encoding="utf-8").strip() + "</span>"


def os_icon(os_name: str) -> str:
    return icon("fontawesome/brands/windows" if "windows" in os_name.lower() else "fontawesome/brands/linux")


def render_machine(machine: Machine) -> str:
    diff = machine.difficulty.lower()
    chips = [
        f'<span class="chip chip-{diff}">{machine.difficulty}</span>',
        f'<span class="chip">{os_icon(machine.os)} {html.escape(machine.os_detail or machine.os)}</span>',
    ]
    if machine.ip:
        chips.append(f'<span class="chip">{icon("material/ip-network")} {html.escape(machine.ip)}</span>')
    chips.append(f'<span class="chip">{icon("material/calendar")} {machine.date}</span>')
    if machine.oscp:
        chips.append('<span class="chip chip-oscp">' + icon("material/check-decagram") + ' OSCP-like</span>')
    attack = ""
    if machine.attack_path:
        attack = (
            '<div class="attack-path"><div class="attack-path-label">Attack path</div>'
            f"<p>{md_inline(machine.attack_path)}</p></div>"
        )
    header = f"""---
title: {machine.name}
description: "{machine.name} ({machine.difficulty} {machine.os}) penetration testing write-up by Julio Nunes: {machine.techniques}"
---

<div class="machine-header" markdown>
<div class="machine-meta" markdown>
<h1>{machine.name}</h1>
<div class="chips" markdown>{" ".join(chips)}</div>
</div>
</div>

{attack}

"""
    return header + machine.body


def render_home(machines: list[Machine]) -> str:
    counts = {d: sum(m.difficulty == d for m in machines) for d in DIFFICULTIES}
    oses = sorted({m.os for m in machines})
    stats = "".join(
        f'<div class="stat stat-{d.lower()}"><span class="stat-num">{counts[d]}</span><span class="stat-label">{d}</span></div>'
        for d in DIFFICULTIES
    )
    diff_buttons = "".join(
        f'<button class="filter-btn" data-filter="difficulty" data-value="{d.lower()}">{d}</button>'
        for d in DIFFICULTIES
        if counts[d]
    )
    os_buttons = "".join(
        f'<button class="filter-btn" data-filter="os" data-value="{o.lower()}">{o}</button>' for o in oses
    )
    cards = []
    for m in sorted(machines, key=lambda x: x.date, reverse=True):
        search = " ".join([m.name, m.os, m.difficulty, m.techniques, m.attack_path]).lower()
        oscp = '<span class="chip chip-oscp">OSCP-like</span>' if m.oscp else ""
        cards.append(
            f"""<a class="machine-card card-{m.difficulty.lower()}" href="{m.slug}/" data-difficulty="{m.difficulty.lower()}" data-os="{m.os.lower()}" data-oscp="{str(m.oscp).lower()}" data-search="{html.escape(search)}">
<div class="card-top"><div><div class="card-name">{m.name}</div><div class="card-sub">{m.os} · {m.date}</div></div></div>
<div class="chips"><span class="chip chip-{m.difficulty.lower()}">{m.difficulty}</span>{oscp}</div>
<p class="card-tech">{md_inline(m.techniques)}</p>
</a>"""
        )
    return f"""---
title: Julio Nunes · Hack The Box Write-ups
hide:
  - navigation
  - toc
---

<div class="hero" markdown>
<p class="hero-kicker">Julio Nunes · Offensive Security</p>
<h1>Hack The Box write-ups</h1>
<p class="hero-sub">My own hands-on write-ups of vulnerable lab machines I have compromised end to end. Each one documents my methodology from reconnaissance to full system compromise: the commands, the reasoning behind every step, and what I learned. Labs are retired machines from the Hack The Box platform.</p>
<div class="hero-links">
<a class="md-button md-button--primary" href="https://www.linkedin.com/in/julio-nunes-sec/">{icon("fontawesome/brands/linkedin")} LinkedIn</a>
<a class="md-button" href="https://github.com/ccnjulio">{icon("fontawesome/brands/github")} GitHub</a>
</div>
<div class="stats"><div class="stat stat-total"><span class="stat-num">{len(machines)}</span><span class="stat-label">Machines rooted</span></div>{stats}</div>
</div>

<div class="filters">
<input type="search" id="machine-search" placeholder="Filter by name or technique (e.g. SSTI, CVE-2021-3560)" aria-label="Filter machines">
<div class="filter-row"><span class="filter-label">Difficulty</span><button class="filter-btn active" data-filter="difficulty" data-value="all">All</button>{diff_buttons}</div>
<div class="filter-row"><span class="filter-label">OS</span><button class="filter-btn active" data-filter="os" data-value="all">All</button>{os_buttons}</div>
<div class="filter-row"><label class="oscp-toggle"><input type="checkbox" id="oscp-only"> OSCP-like only</label></div>
</div>

<div class="machine-grid">
{chr(10).join(cards)}
</div>
<p id="no-results" hidden>No machine matches these filters.</p>

<p class="disclaimer">All targets are intentionally vulnerable lab machines; only retired Hack The Box machines are published, in line with the platform's content policy. These write-ups are for educational purposes; do not use these techniques against systems you are not authorized to test. <strong>OSCP-like</strong> marks machines on <a href="https://docs.google.com/spreadsheets/d/1dwSMIAPIam0PuRBkCiDI88pU3yzrqqHkDtBngUHNCw8/">TJ Null's OSCP preparation list</a>.</p>
"""


def main() -> None:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    DOCS.mkdir(parents=True)
    shutil.copytree(SITE / "assets", DOCS / "assets")

    machines = parse_index()
    nav: dict[str, list[tuple[str, str]]] = {d: [] for d in DIFFICULTIES}
    for m in machines:
        parse_writeup(m)
        out = DOCS / m.slug
        if (m.folder / "images").exists():
            shutil.copytree(m.folder / "images", out / "images")
        (out / "index.md").write_text(render_machine(m), encoding="utf-8")
        nav[m.difficulty].append((m.name, f"{m.slug}/index.md"))

    (DOCS / "index.md").write_text(render_home(machines), encoding="utf-8")

    nav_lines = ["nav:", "  - Home: index.md"]
    for d in DIFFICULTIES:
        if nav[d]:
            nav_lines.append(f"  - {d}:")
            nav_lines += [f"      - {name}: {path}" for name, path in nav[d]]
    (BUILD / "mkdocs.yml").write_text(
        "INHERIT: ../mkdocs.yml\n"
        "docs_dir: docs\n"
        "site_dir: site\n"
        + "\n".join(nav_lines)
        + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(machines)} machine pages in {DOCS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
