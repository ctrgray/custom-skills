#!/usr/bin/env python3
"""Copy a skill, and every skill it calls, out of skills/ to where an agent will find it.

Usage: tools/export_skill.py <name> <dest> [--replace]

<dest> is one of:
  claude    ~/.claude/skills            (Claude Code, every project on this computer)
  codex     ~/.agents/skills            (Codex, every project on this computer)
  both      both of the above
  PATH      a repo: PATH/.claude/skills and PATH/.agents/skills

The skills are scanned first; any HIGH finding stops the export. Files are copied, never symlinked, so the
result works on another computer. Existing folders are left alone unless you pass --replace.
"""

import argparse
import io
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
import scan as scanner  # noqa: E402


class ExportError(Exception):
    pass


def with_dependencies(skills_dir, name):
    """The skill plus everything it calls, recursively, in a stable order."""
    order, seen, stack = [], set(), [name]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        if not common.valid_name(n) or not (skills_dir / n).is_dir() or (skills_dir / n).is_symlink():
            needed_by = "" if n == name else " (needed as a dependency)"
            raise ExportError(f"skill {n!r} isn't in skills/{needed_by}; import it first")
        seen.add(n)
        order.append(n)
        stack.extend(sorted(common.calls(skills_dir / n) - seen, reverse=True))
    return order


def destinations(dest, home=None):
    home = pathlib.Path(home) if home else pathlib.Path.home()
    presets = {
        "claude": [home / ".claude/skills"],
        "codex": [home / ".agents/skills"],
        "both": [home / ".claude/skills", home / ".agents/skills"],
    }
    if dest in presets:
        return presets[dest]
    repo = pathlib.Path(dest).expanduser().resolve()
    if not repo.is_dir():
        raise ExportError(f"{dest} is not a folder (or one of: claude, codex, both)")
    return [repo / ".claude/skills", repo / ".agents/skills"]


def export(name, dest, root=common.ROOT, replace=False, home=None, out=sys.stdout):
    skills_dir = pathlib.Path(root) / "skills"
    names = with_dependencies(skills_dir, name)
    report = io.StringIO()
    if scanner.scan(skills_dir, names, quiet=True, out=report):
        raise ExportError("HIGH findings, nothing copied:\n" + report.getvalue().rstrip())
    targets = destinations(dest, home)
    clashes = [t / n for t in targets for n in names if (t / n).exists() or (t / n).is_symlink()]
    if clashes and not replace:
        raise ExportError("already there (pass --replace to overwrite): " + ", ".join(map(str, clashes)))
    for t in targets:
        t.mkdir(parents=True, exist_ok=True)
        for n in names:
            target = t / n
            if target.is_symlink():
                target.unlink()  # remove the link only, never what it points to
            elif target.exists():
                shutil.rmtree(target)
            shutil.copytree(skills_dir / n, target, symlinks=True)
        print(f"copied {', '.join(names)} to {t}", file=out)
    return names, targets


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("dest")
    ap.add_argument("--replace", action="store_true")
    args = ap.parse_args(argv)
    try:
        export(args.name, args.dest, replace=args.replace)
    except ExportError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
