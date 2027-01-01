# HTB-Writeups

**🌐 Browse the write-ups on the website: [z0r4-reps.github.io/HTB-Writeups](https://z0r4-reps.github.io/HTB-Writeups/)**

Personal collection of write-ups for [Hack The Box](https://www.hackthebox.com/) machines I have solved. Each write-up documents the path from enumeration to root: the tools, the reasoning, and the lessons learned along the way.

> **Disclaimer:** These write-ups are for educational purposes only and cover intentionally vulnerable lab machines on the Hack The Box platform. Only retired machines are published, in line with HTB's content policy. Do not use these techniques against systems you are not authorized to test.

## Machines

**Total: 14** · 🟢 Easy: 14 · 🟡 Medium: 0 · 🔴 Hard: 0 · 🟣 Insane: 0

Machines are listed in the order I solved them. Click a machine name to open its write-up. Each write-up opens with a one-line **attack path** summarizing the full chain.

✅ **OSCP-like:** the machine is on [TJ Null's OSCP preparation list](https://docs.google.com/spreadsheets/d/1dwSMIAPIam0PuRBkCiDI88pU3yzrqqHkDtBngUHNCw8/) (NetSecFocus Trophy Room, PWK V3 section).

### 🟢 Easy

| Date | Machine | OS | OSCP-like | Key techniques |
|------|---------|----|:---------:|----------------|
| 2026-12-02 | [Cap](Easy/Cap/README.md) | Linux |  | IDOR, PCAP analysis, Linux capabilities |
| 2026-12-02 | [Jerry](Easy/Jerry/README.md) | Windows |  | Tomcat Manager default creds, WAR deploy RCE |
| 2026-12-02 | [Sau](Easy/Sau/README.md) | Linux | ✅ | SSRF (CVE-2023-27163), Maltrail RCE, systemctl pager escape (CVE-2023-26604) |
| 2026-12-03 | [GoodGames](Easy/GoodGames/README.md) | Linux |  | SQLi auth bypass, SSTI RCE, Docker escape via SUID bash |
| 2026-12-04 | [Devvortex](Easy/Devvortex/README.md) | Linux |  | Vhost enum, Joomla info disclosure (CVE-2023-23752), apport-cli pager escape (CVE-2023-1326) |
| 2026-12-05 | [Paper](Easy/Paper/README.md) | Linux |  | WordPress draft disclosure (CVE-2019-17671), chatbot file read, password reuse, polkit (CVE-2021-3560) |
| 2026-12-07 | [Writeup](Easy/Writeup/README.md) | Linux |  | CMS Made Simple SQLi (CVE-2019-9053), salted MD5 crack, `staff` group PATH hijack |
| 2026-12-08 | [Precious](Easy/Precious/README.md) | Linux |  | pdfkit command injection (CVE-2022-25765), Bundler config creds, Ruby YAML deserialization |
| 2026-12-09 | [BoardLight](Easy/BoardLight/README.md) | Linux | ✅ | Vhost enum, Dolibarr code injection (CVE-2023-30253), password reuse, Enlightenment SUID (CVE-2022-37706) |
| 2026-12-14 | [Driver](Easy/Driver/README.md) | Windows |  | HTTP Basic default creds, SCF SMB hash capture, NetNTLMv2 crack, PrintNightmare (CVE-2021-1675) |
| 2026-12-14 | [Cicada](Easy/Cicada/README.md) | Windows | ✅ | SMB share creds, password spray, AD description leak, SeBackupPrivilege SAM dump, Pass-the-Hash |
| 2026-12-15 | [TwoMillion](Easy/TwoMillion/README.md) | Linux |  | Obfuscated JS invite API, mass assignment, API command injection, `.env` creds, OverlayFS LPE (CVE-2023-0386) |
| 2026-12-16 | [SteamCloud](Easy/SteamCloud/README.md) | Linux |  | Anonymous Kubelet API, pod exec RCE, service-account token theft, `hostPath` pod escape to node |
| 2027-01-01 | [Buff](Easy/Buff/README.md) | Windows |  | Gym Management System 1.0 unauthenticated upload RCE (EDB-48506), Chisel port forward, CloudMe 1.11.2 buffer overflow (EDB-48389) |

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
