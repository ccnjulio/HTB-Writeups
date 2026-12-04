# HTB-Writeups

Personal collection of write-ups for [Hack The Box](https://www.hackthebox.com/) machines I have solved. Each write-up documents the path from enumeration to root: the tools, the reasoning, and the lessons learned along the way.

> **Disclaimer:** These write-ups are for educational purposes only and cover intentionally vulnerable lab machines on the Hack The Box platform. Only retired machines are published, in line with HTB's content policy. Do not use these techniques against systems you are not authorized to test.

## Machines

**Total: 5** · 🟢 Easy: 5 · 🟡 Medium: 0 · 🔴 Hard: 0 · 🟣 Insane: 0

Click a machine name to open its write-up.

### 🟢 Easy

| Machine | OS | Date | Key techniques |
|---------|----|------|----------------|
| [Cap](Easy/Cap/README.md) | Linux | 2026-12-02 | IDOR, PCAP analysis, Linux capabilities |
| [Devvortex](Easy/Devvortex/README.md) | Linux | 2026-12-04 | Vhost enum, Joomla info disclosure (CVE-2023-23752), apport-cli pager escape (CVE-2023-1326) |
| [GoodGames](Easy/GoodGames/README.md) | Linux | 2026-12-03 | SQLi auth bypass, SSTI RCE, Docker escape via SUID bash |
| [Jerry](Easy/Jerry/README.md) | Windows | 2026-12-02 | Tomcat Manager default creds, WAR deploy RCE |
| [Sau](Easy/Sau/README.md) | Linux | 2026-12-02 | SSRF (CVE-2023-27163), Maltrail RCE, systemctl pager escape (CVE-2023-26604) |

### 🟡 Medium

_Coming soon._

### 🔴 Hard

_Coming soon._

### 🟣 Insane

_Coming soon._

## Structure

The repository is organized by difficulty. Each machine lives in its own folder inside its difficulty, with the write-up in `README.md` and screenshots in `images/`.

```
HTB-Writeups/
├── README.md
├── Easy/
│   └── <Machine>/
│       ├── README.md
│       └── images/
├── Medium/
├── Hard/
└── Insane/
```
