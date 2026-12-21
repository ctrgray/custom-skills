#!/usr/bin/env python3
"""Copy one skill from a local copy of mattpocock/skills into skills/<name>/ and record where it came from.

Usage: tools/import_skill.py <name> [--from PATH] [--replace] [--allow-in-progress]

--from defaults to the newest installed Claude Code plugin cache
(~/.claude/plugins/cache/mattpocock/mattpocock-skills/<version>). It can also be a local git clone of
github.com/mattpocock/skills. This tool never downloads anything.

After copying it writes skills/<name>/PROVENANCE.md (source, version, date, license, sha256 of each file), adds a
row to UPSTREAM.md, lists skills this one calls that you haven't imported, and scans the new folder.
"""

import argparse
import datetime
import json
import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
import scan as scanner  # noqa: E402

PLUGIN_CACHE = pathlib.Path.home() / ".claude/plugins/cache/mattpocock/mattpocock-skills"
UPSTREAM_URL = "https://github.com/mattpocock/skills"


class ImportError_(Exception):
    pass


def _version_key(p):
    return tuple(int(x) if x.isdigit() else 0 for x in p.name.split("."))


def default_source():
    if not PLUGIN_CACHE.is_dir():
        raise ImportError_(f"no plugin cache at {PLUGIN_CACHE}; pass --from PATH to a local clone")
    versions = sorted((p for p in PLUGIN_CACHE.iterdir() if p.is_dir() and (p / "skills").is_dir()),
                      key=_version_key)
    if not versions:
        raise ImportError_(f"no versions with a skills/ folder in {PLUGIN_CACHE}")
    return versions[-1]


def source_version(src):
    if (src / ".git").exists():
        r = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True, text=True)
        if r.returncode == 0:
            return f"commit {r.stdout.strip()}"
    pj = src / ".claude-plugin/plugin.json"
    if pj.is_file():
        try:
            return f"plugin {json.loads(pj.read_text())['version']}"
        except (ValueError, KeyError):
            pass
    return "unknown version"


def locate(src, name, allow_in_progress=False):
    hits = sorted(p for p in (src / "skills").glob(f"*/{name}") if p.is_dir() and not p.is_symlink())
    if not hits:
        raise ImportError_(f"no skill named {name!r} under {src / 'skills'}")
    if len(hits) > 1:
        raise ImportError_(f"{name!r} is in more than one category: {', '.join(str(h) for h in hits)}")
    category = hits[0].parent.name
    if category == "deprecated":
        raise ImportError_(f"{name!r} is deprecated upstream; not importing it")
    if category == "in-progress" and not allow_in_progress:
        raise ImportError_(f"{name!r} is marked in-progress upstream; pass --allow-in-progress to import it anyway")
    return hits[0]


def _copy_tree(src_dir, dest_dir):
    """Copy regular files only, with plain permissions. Refuses symlinks."""
    for rel in common.skill_files(src_dir):
        s = src_dir / rel
        if s.is_symlink():
            raise ImportError_(f"{s} is a symlink; refusing to import a skill that contains one")
    dest_dir.mkdir(parents=True)
    for rel in common.skill_files(src_dir):
        s, d = src_dir / rel, dest_dir / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(s.read_bytes())
        d.chmod(0o644)  # executable bits are dropped; scan.py reports scripts for reading


def _provenance(name, upstream_rel, version, license_text, files):
    today = datetime.date.today().isoformat()
    lines = [
        f"# Provenance: {name}",
        "",
        f"Copied from Matt Pocock's skills ({UPSTREAM_URL}), `{upstream_rel}`, {version}, on {today}.",
        "Edits made here are local; `tools/scan.py` lists every file that differs from the hashes below.",
        "",
        "## Files at import (sha256)",
        "",
        *[f"{sha}  {rel}" for rel, sha in files],
        "",
        "## License",
        "",
        "```",
        license_text.strip(),
        "```",
        "",
    ]
    return "\n".join(lines), today


def _update_upstream_table(root, name, upstream_rel, version, today):
    path = root / "UPSTREAM.md"
    text = path.read_text() if path.is_file() else "# Imported skills\n\n| Skill | Upstream path | Version | Imported |\n|---|---|---|---|\n"
    row = f"| `{name}` | `{upstream_rel}` | {version} | {today} |"
    lines = [ln for ln in text.splitlines() if not ln.startswith(f"| `{name}` |")]
    lines.append(row)
    path.write_text("\n".join(lines) + "\n")


def import_skill(name, src=None, root=common.ROOT, replace=False, allow_in_progress=False, out=sys.stdout):
    if not common.valid_name(name):
        raise ImportError_(f"invalid skill name {name!r}")
    root = pathlib.Path(root)
    src = pathlib.Path(src).expanduser().resolve() if src else default_source()
    license_file = src / "LICENSE"
    if not license_file.is_file():
        raise ImportError_(f"no LICENSE in {src}; refusing to copy without the license notice")
    skill_src = locate(src, name, allow_in_progress)
    dest = root / "skills" / name
    if dest.exists() or dest.is_symlink():
        if not replace:
            raise ImportError_(f"skills/{name} already exists; pass --replace to overwrite it (your edits will be lost)")
        if dest.is_symlink():
            dest.unlink()
        else:
            shutil.rmtree(dest)
    version = source_version(src)
    upstream_rel = skill_src.relative_to(src).as_posix()
    _copy_tree(skill_src, dest)
    files = [(rel, common.sha256(dest / rel)) for rel in common.skill_files(dest)]
    text, today = _provenance(name, upstream_rel, version, license_file.read_text(), files)
    (dest / "PROVENANCE.md").write_text(text)
    _update_upstream_table(root, name, upstream_rel, version, today)
    print(f"imported {name} from {upstream_rel} ({version}) into skills/{name}", file=out)

    local = {p.name for p in (root / "skills").iterdir() if p.is_dir()}
    missing = sorted(common.calls(dest) - local)
    if missing:
        print(f"it calls skills you haven't imported: {', '.join(missing)}", file=out)
        print("  import each with tools/import_skill.py <name>, or edit the call out of the skill", file=out)
    print("scan:", file=out)
    high = scanner.scan(root / "skills", [name], out=out)
    print("read every file before using it" + (" (and resolve the HIGH findings)" if high else ""), file=out)
    return dest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--from", dest="src")
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--allow-in-progress", action="store_true")
    args = ap.parse_args(argv)
    try:
        import_skill(args.name, args.src, replace=args.replace, allow_in_progress=args.allow_in_progress)
    except ImportError_ as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
