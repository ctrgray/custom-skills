#!/usr/bin/env python3
"""Security and consistency review of the skills in skills/.

Usage: tools/scan.py [skill ...]           scan the named skills, or all of them
       tools/scan.py --quiet [skill ...]   only HIGH findings and the summary lines

Prints file:line, severity and rule for every finding. HIGH means "don't use this until it's fixed or reviewed";
REVIEW means "read this part with care". Exits 1 if any HIGH finding remains, 2 on usage errors.

A HIGH finding about an executable or non-text file, or an HTML comment, can be cleared for one exact file
version by listing it in the skill's REVIEWED.txt as `<sha256>  <path>  # why`. Editing the file voids the entry.
Hidden Unicode and broken frontmatter can never be cleared that way.
"""

import argparse
import pathlib
import re
import stat
import sys
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlparse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

TEXT_EXT = {".md", ".yaml", ".yml"}

# Characters that render as nothing (or reorder text) and so can hide instructions from a human reader.
HIDDEN = re.compile(
    "[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e"
    "\u2060-\u2064\u2066-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e007f\U000e0100-\U000e01ef]"
)
HTML_COMMENT = re.compile(r"<!--")
URL = re.compile(r"https?://[^\s)>\]\"'`]+")

REVIEW_RULES = [
    ("shell or network command", re.compile(
        r"\b(curl|wget|eval|exec|base64|sudo|ssh|scp|rsync|nc|netcat|chmod|chown|crontab)\b"
        r"|\|\s*(ba|z|da)?sh\b|\brm\s+-\w*(rf|fr)\w*")),
    ("agent permission or hook change", re.compile(
        r"settings(\.local)?\.json|\bhooks?\b|\bpermissions?\b|bypassPermissions|--dangerously|allowedTools"
        r"|allow_implicit_invocation:\s*true|dontAsk|--yolo|approval[_-]policy|sandbox", re.I)),
    ("sensitive path or credential", re.compile(
        r"~/\.ssh|\.ssh/|(^|[\s/`\"'])\.env\b|credential|\btokens?\b|keychain|keyring|\.netrc|auth\.json"
        r"|api[_-]?key|password|secret", re.I)),
]

SETUP_HINT = re.compile(r"setup-matt-pocock-skills|docs/agents/")


def hidden_chars(line):
    """Invisible characters in a line, sorted. One emoji presentation selector (U+FE0E/U+FE0F) directly after a
    symbol, as in "➡️", is normal text and allowed. Runs of selectors, or selectors after letters, can smuggle
    hidden data, so they still count."""
    found = set()
    for m in HIDDEN.finditer(line):
        i, ch = m.start(), m.group()
        if ch in "\ufe0e\ufe0f" and i > 0:
            prev = line[i - 1]
            nxt = line[i + 1] if i + 1 < len(line) else ""
            if unicodedata.category(prev) in ("So", "Sm") and not HIDDEN.match(nxt or "a"):
                continue
        found.add(ch)
    return sorted(found)


@dataclass
class Finding:
    severity: str  # HIGH or REVIEW
    skill: str
    where: str     # file or file:line
    rule: str

    def __str__(self):
        return f"{self.severity:6}  {self.skill}/{self.where}  {self.rule}"


def scan_skill(skill_dir, local_skills=None):
    """Return (findings, summary) for one skill folder. Never follows symlinks and never executes anything."""
    skill_dir = pathlib.Path(skill_dir)
    name = skill_dir.name
    findings = []
    add = lambda sev, where, rule: findings.append(Finding(sev, name, where, rule))  # noqa: E731
    if local_skills is None:
        local_skills = {p.name for p in skill_dir.parent.iterdir() if p.is_dir()}

    if not common.valid_name(name):
        add("HIGH", "", "folder name must be lowercase letters, digits and hyphens")
    if skill_dir.is_symlink():
        add("HIGH", "", "skill folder is a symlink")
        return findings, f"{name}: skipped (symlink)"

    reviewed = common.read_hash_file(skill_dir / "REVIEWED.txt")
    files = common.skill_files(skill_dir)
    hashes = {}
    domains = set()
    words = 0

    def clearable(rel, rule):
        """HIGH unless REVIEWED.txt vouches for this exact file version."""
        if rel in reviewed:
            if reviewed[rel] == hashes.get(rel):
                add("REVIEW", rel, f"{rule} (cleared in REVIEWED.txt)")
                return
            add("HIGH", rel, f"{rule} (REVIEWED.txt entry is stale: the file changed since it was reviewed)")
            return
        add("HIGH", rel, rule)

    for rel in files:
        p = skill_dir / rel
        if p.is_symlink():
            add("HIGH", rel, "symlink (not followed)")
            continue
        data = p.read_bytes()
        hashes[rel] = common.sha256(p)
        if p.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
            clearable(rel, "executable bit set")
        if p.suffix.lower() not in TEXT_EXT and rel not in common.META_FILES:
            clearable(rel, f"not a markdown or yaml file ({p.suffix or 'no extension'}); read it in full")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            add("HIGH", rel, "not valid UTF-8 text")
            continue
        words += len(text.split())
        for n, line in enumerate(text.splitlines(), 1):
            for ch in hidden_chars(line):
                add("HIGH", f"{rel}:{n}", f"hidden Unicode character U+{ord(ch):04X}")
            if HTML_COMMENT.search(line) and rel not in common.META_FILES:
                clearable(f"{rel}", f"HTML comment at line {n} (invisible when rendered)")
            if rel in common.META_FILES:
                continue  # this repo's own bookkeeping: checked for hidden text only
            for rule, rx in REVIEW_RULES:
                if rx.search(line):
                    add("REVIEW", f"{rel}:{n}", rule)
            for url in URL.findall(line):
                host = urlparse(url).hostname or url
                domains.add(host)
                add("REVIEW", f"{rel}:{n}", f"link to {host}")

    # Frontmatter
    skill_md = skill_dir / "SKILL.md"
    fm = None
    invocation = ""
    if "SKILL.md" not in hashes:
        add("HIGH", "SKILL.md", "missing")
    else:
        fm = common.frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        if fm is None:
            add("HIGH", "SKILL.md", "no frontmatter")
        else:
            if fm.get("name") != name:
                add("HIGH", "SKILL.md", f"frontmatter name {fm.get('name')!r} doesn't match folder {name!r}")
            if not fm.get("description"):
                add("HIGH", "SKILL.md", "frontmatter has no description")
            if fm.get("disable-model-invocation", "").lower() == "true":
                invocation = ", runs only when you type it"

    # Dependencies
    for dep in sorted(common.calls(skill_dir) - local_skills):
        add("REVIEW", "", f"calls skill {dep!r}, which isn't in skills/ (import it or edit the call out)")
    for rel in files:
        p = skill_dir / rel
        if rel.endswith(".md") and rel not in common.META_FILES and not p.is_symlink():
            if SETUP_HINT.search(p.read_text(encoding="utf-8", errors="replace")):
                add("REVIEW", rel, "expects per-repo setup (setup-matt-pocock-skills or docs/agents/*)")
                break

    # Drift from the imported upstream files
    provenance = common.read_hash_file(skill_dir / "PROVENANCE.md")
    if provenance:
        for rel, sha in sorted(provenance.items()):
            if rel not in hashes:
                add("REVIEW", rel, "removed since import")
            elif hashes[rel] != sha:
                add("REVIEW", rel, "modified since import")
        for rel in sorted(set(hashes) - set(provenance) - common.META_FILES):
            add("REVIEW", rel, "added locally since import")

    high = sum(f.severity == "HIGH" for f in findings)
    origin = "imported" if provenance else "local"
    summary = (f"{name}: {len(files)} files, {words} words, {high} HIGH, {len(findings) - high} REVIEW"
               f" ({origin}{invocation})")
    if domains:
        summary += f"; links to: {', '.join(sorted(domains))}"
    return findings, summary


def scan(skills_dir, names=None, quiet=False, out=sys.stdout):
    """Scan skills; print findings; return the number of HIGH findings."""
    skills_dir = pathlib.Path(skills_dir)
    present = sorted(p.name for p in skills_dir.iterdir() if p.is_dir() or p.is_symlink()) if skills_dir.is_dir() else []
    names = names or present
    total_high = 0
    for name in names:
        if not common.valid_name(name) or name not in present:
            print(f"HIGH    {name}  no such skill in {skills_dir}", file=out)
            total_high += 1
            continue
        findings, summary = scan_skill(skills_dir / name, set(present))
        for f in findings:
            if not quiet or f.severity == "HIGH":
                print(f, file=out)
        print(f"== {summary}", file=out)
        total_high += sum(f.severity == "HIGH" for f in findings)
    if not names:
        print("no skills to scan", file=out)
    return total_high


def main(argv=None, root=common.ROOT):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    high = scan(pathlib.Path(root) / "skills", args.skills, args.quiet)
    print(f"{high} HIGH finding(s)" if high else "no HIGH findings")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
