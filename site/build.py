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
# Dark-theme difficulty colors (same as extra.css), used on the social preview cards.
CARD_COLORS = {"Easy": "#4ade80", "Medium": "#fbbf24", "Hard": "#f87171", "Insane": "#c084fc"}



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


def plain(text: str) -> str:
    """Markdown inline -> plain text, quoted for YAML front matter."""
    text = re.sub(r"[`*]", "", text)
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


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
    # "status: oscp" makes MkDocs Material add a marker next to this page in the left menu
    # (styled as an "OSCP" tag in extra.css; tooltip text comes from extra.status in mkdocs.yml).
    status = "status: oscp\n" if machine.oscp else ""
    # Social preview card (link preview on LinkedIn etc.), see site/layouts/writeup.yml
    label = " · ".join([machine.difficulty, machine.os] + (["OSCP-like"] if machine.oscp else [])).upper()
    card = (
        "card:\n"
        f"  label: {plain(label)}\n"
        f"  color: \"{CARD_COLORS[machine.difficulty]}\"\n"
        f"  detail: {plain(machine.techniques)}\n"
    )
    header = f"""---
title: {machine.name}
{status}{card}hide:
  - toc
description: "{machine.name} ({machine.difficulty} {machine.os}) penetration testing write-up by z0r4: {machine.techniques}"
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


# Keyword -> skill tag shown in "Techniques practiced" (matched against key techniques + attack path).
SKILLS = [  # (tag, phase, keywords)
    ("Virtual host enumeration", "Enumeration", ["vhost"]),
    ("Traffic analysis (PCAP)", "Enumeration", ["pcap"]),
    ("File read / info disclosure", "Enumeration", ["file read", "disclosure"]),
    ("SQL injection", "Initial access", ["sqli", "sql injection"]),
    ("SSTI", "Initial access", ["ssti"]),
    ("SSRF", "Initial access", ["ssrf"]),
    ("IDOR", "Initial access", ["idor"]),
    ("Command injection / RCE", "Initial access", ["command injection", "rce"]),
    ("Public CVE exploitation", "Initial access", ["cve-"]),
    ("Password cracking", "Initial access", ["crack"]),
    ("Credential reuse", "Initial access", ["password reuse", "default creds"]),
    ("Sudo misconfiguration", "Privilege escalation", ["sudo"]),
    ("Linux capabilities", "Privilege escalation", ["capabilit"]),
    ("Container escape", "Privilege escalation", ["docker"]),
]
PHASES = ["Enumeration", "Initial access", "Privilege escalation"]
TOP_SKILLS_PER_PHASE = 5  # keep the home block compact as write-ups grow


def skill_counts(machines: list[Machine]) -> list[tuple[str, str, int]]:
    found = []
    for name, phase, keys in SKILLS:
        n = sum(any(k in (m.techniques + " " + m.attack_path).lower() for k in keys) for m in machines)
        if n:
            found.append((name, phase, n))
    for os_name in sorted({m.os for m in machines}):
        found.append((f"{os_name} privilege escalation", "Privilege escalation", sum(m.os == os_name for m in machines)))
    return sorted(found, key=lambda x: (-x[2], x[0].lower()))


def render_skills(machines: list[Machine]) -> str:
    """'Techniques practiced' block, grouped by attack phase."""
    found = skill_counts(machines)
    cols = []
    for ph in PHASES:
        top = [(n, c) for n, p, c in found if p == ph][:TOP_SKILLS_PER_PHASE]
        items = "".join(f'<li>{html.escape(n)} <span class="sp-n">{c}</span></li>' for n, c in top)
        if items:
            cols.append(f'<div class="sp-col"><div class="sp-title">{ph}</div><ul>{items}</ul></div>')
    return (
        '<div class="skills-phases"><div class="skills-label">Techniques practiced</div>'
        f'<div class="sp-grid">{"".join(cols)}</div></div>'
    )


def render_home(machines: list[Machine]) -> str:
    counts = {d: sum(m.difficulty == d for m in machines) for d in DIFFICULTIES}
    stats = "".join(
        f'<div class="stat stat-{d.lower()}"><span class="stat-num">{counts[d]}</span><span class="stat-label">{d}</span></div>'
        for d in DIFFICULTIES
        if counts[d]  # empty difficulties stay hidden until they have a write-up
    )
    sections = []
    for d in (x for x in DIFFICULTIES if counts[x]):
        cards = []
        for m in sorted((x for x in machines if x.difficulty == d), key=lambda x: x.date, reverse=True):
            oscp = '<span class="chip chip-oscp">OSCP-like</span>' if m.oscp else ""
            cards.append(
                f"""<a class="machine-card card-{d.lower()}{' is-oscp' if m.oscp else ''}" href="{m.slug}/" aria-label="Read the {m.name} write-up">
<div class="card-name">{m.name}</div>
<div class="card-meta"><span class="card-sub">{os_icon(m.os)} {m.os} · {m.date}</span><span class="chips">{oscp}</span></div>
<p class="card-tech">{md_inline(m.techniques)}</p>
<div class="card-foot"><span class="card-kicker">HTB machine write-up</span><span class="card-cta">Read write-up {icon("material/arrow-right")}</span></div>
</a>"""
            )
        body = f'<div class="machine-grid">\n{chr(10).join(cards)}\n</div>'
        sections.append(
            f'<section class="difficulty-section">\n<h2 class="section-title title-{d.lower()}">{d} '
            f'<span class="section-count">{counts[d]}</span></h2>\n{body}\n</section>'
        )
    # No "title:" here: the home page tab title is just the site name (a title equal to it repeated it).
    return f"""---
card:
  title: Hack The Box write-ups
  label: "{len(machines)} MACHINES ROOTED · FROM RECON TO ROOT"
  color: "#2dd4bf"
  detail: "Hands-on penetration testing write-ups: the commands, the reasoning behind every step, and what I learned."
hide:
  - navigation
  - toc
---

<div class="hero" markdown>
<p class="hero-kicker"><span style="text-transform: none">z0r4</span> · Offensive Security</p>
<h1>Hack The Box write-ups</h1>
<p class="hero-about">I'm <strong>z0r4</strong>, an offensive security professional looking for my first role in penetration testing. <a href="https://www.linkedin.com/in/julio-nunes-sec/" target="_blank" rel="noopener">Connect with me on LinkedIn →</a></p>
<p class="hero-sub">My own hands-on write-ups of vulnerable lab machines I have compromised end to end. Each one documents my methodology from reconnaissance to full system compromise: the commands, the reasoning behind every step, and what I learned. Labs are retired machines from the Hack The Box platform.</p>
<div class="stats"><div class="stat stat-total"><span class="stat-num">{len(machines)}</span><span class="stat-label">Machines rooted</span></div>{stats}</div>
{render_skills(machines)}
</div>

<div class="writeups">
<input type="checkbox" id="oscp-only" class="oscp-toggle-input">
<div class="writeups-bar"><label for="oscp-only" class="oscp-toggle">Show only OSCP-like machines</label></div>

{chr(10).join(sections)}
</div>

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

    # Left menu: Home, then a "Machine write-ups" section with one collapsible group per
    # difficulty (newest first). New write-ups appear here automatically.
    nav_lines = ["nav:", "  - Home: index.md", "  - Machine write-ups:"]
    for d in DIFFICULTIES:
        if nav[d]:
            nav_lines.append(f"      - {d} ({len(nav[d])}):")
            nav_lines += [f"          - {name}: {path}" for name, path in reversed(nav[d])]
    (BUILD / "mkdocs.yml").write_text(
        "INHERIT: ../mkdocs.yml\n"
        "docs_dir: docs\n"
        "site_dir: site\n"
        "theme:\n  name: material\n  custom_dir: ../overrides\n"
        + "\n".join(nav_lines)
        + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(machines)} machine pages in {DOCS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
