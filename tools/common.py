"""Shared helpers for the pocock-replica tools. Standard library only."""

import hashlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
HASH_LINE = re.compile(r"^([0-9a-f]{64})  (\S.*?)(?:\s+#.*)?$")

# Files this repo adds to a skill folder; they are not part of the upstream skill.
META_FILES = {"PROVENANCE.md", "REVIEWED.txt"}

# A skill "calls" another when a line tells the agent to use the Skill tool with a quoted name,
# e.g. Call the Skill tool twice, for "grilling" and "domain-modeling".
_CALL_LINE = re.compile(r"skill tool", re.I)
_QUOTED_NAME = re.compile(r"[\"`]([a-z0-9][a-z0-9-]*)[\"`]")
# Softer mentions: a slash command (`/wait-what`) or "the `pr` skill".
_SLASH = re.compile(r"(?<![\w/.~-])/([a-z][a-z0-9]*(?:-[a-z0-9]+)+)\b")
_NAMED_SKILL = re.compile(r"`([a-z0-9][a-z0-9-]*)` skill")


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def valid_name(name):
    return bool(NAME_RE.match(name or ""))


def skill_files(skill_dir):
    """Every file and symlink under a skill folder, as sorted relative POSIX paths. Never follows symlinks."""
    skill_dir = pathlib.Path(skill_dir)
    out = []
    for p in skill_dir.rglob("*"):
        if p.is_symlink() or p.is_file():
            out.append(p.relative_to(skill_dir).as_posix())
    return sorted(out)


def frontmatter(text):
    """Parse the simple `key: value` frontmatter at the top of a SKILL.md. Returns None if there is none."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    data = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip().strip("\"'")
    return data


def _md_texts(skill_dir):
    for rel in skill_files(skill_dir):
        p = pathlib.Path(skill_dir) / rel
        if rel.endswith(".md") and rel not in META_FILES and not p.is_symlink():
            yield p.read_text(encoding="utf-8", errors="replace")


def calls(skill_dir):
    """Skills this skill tells the agent to load (hard dependencies)."""
    own = pathlib.Path(skill_dir).name
    found = set()
    for text in _md_texts(skill_dir):
        for line in text.splitlines():
            if _CALL_LINE.search(line):
                found.update(_QUOTED_NAME.findall(line))
    found.discard(own)
    return found


def mentions(skill_dir):
    """Other skills named in passing (slash commands, "the `x` skill"). Informational only."""
    own = pathlib.Path(skill_dir).name
    found = set()
    for text in _md_texts(skill_dir):
        found.update(_SLASH.findall(text))
        found.update(_NAMED_SKILL.findall(text))
    found.discard(own)
    return found


def read_hash_file(path):
    """Read `<sha256>  <relative path>` lines (PROVENANCE.md, REVIEWED.txt). Returns {path: sha}."""
    path = pathlib.Path(path)
    if not path.is_file() or path.is_symlink():
        return {}
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = HASH_LINE.match(line.strip())
        if m:
            out[m.group(2)] = m.group(1)
    return out
