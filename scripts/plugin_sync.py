#!/usr/bin/env python3
"""Keep the generated aggregate payload in sync with the source skills.

The canonical aggregate under ``skills/bionemo-agent-toolkit/`` is a *generated*
copy of the source skills, and the marketplace catalogs ship that payload
directly. The temporary ``plugins -> skills`` symlink preserves the old plugin
path for compatibility. The nightly source sync rebuilds the aggregate; local
source edits also need a rebuild to keep the distributed payload current.

This script enforces two invariants:

  1. COVERAGE  — every distributable source skill is listed in ``skills.sh.json``.
  2. FRESHNESS — for every listed skill, the aggregate skill folder is an exact
                 copy of the source skill folder (including ``evals/`` — NVIDIA Skills
                 Tier 3 requires the eval dataset in the validated payload).

Modes:
  --check  (CI + local)  exit non-zero and report if anything is out of sync.
  --write  (contributor) rebuild the payload to match ``skills.sh.json``.
           (Coverage gaps are NOT auto-fixed — adding a skill to a grouping in
           skills.sh.json is a human decision; --check will tell you.)

Usage:
  python -m pip install -r scripts/requirements-plugin-sync.txt
  python scripts/plugin_sync.py --check
  python scripts/plugin_sync.py --write

Skills registered in components.d mirror their catalog copies, including
signing/eval artifacts. Native skills retain validation artifacts generated
directly in the aggregate by BAT's signing service.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO / "skills"
AGGREGATE_ROOT = SKILLS_ROOT / "bionemo-agent-toolkit"
AGGREGATE_SKILLS = AGGREGATE_ROOT / "skills"
LEGACY_PLUGINS = REPO / "plugins"
CONFIG = REPO / "skills.sh.json"

# Source roots that hold distributable skills.
SOURCE_ROOTS = ["nim-skills", "library-skills", "open-models-skills", "workflows"]
# Path segments that never contain a distributable skill.
EXCLUDE_SEGMENTS = {"plugins", "vendor", "evals", "node_modules", ".git"}
# Files/dirs ignored when copying/comparing (never part of the payload).
# `.skillsource.json` is skills.sh metadata that the generator strips from the payload.
JUNK = {".DS_Store", "__pycache__", ".skillsource.json", "node_modules"}
# Subdirectories of a skill that are stripped from the aggregate payload.
# Empty: the aggregate is a full copy. ``evals/`` is intentionally kept because
# NVIDIA Skills Tier 3 (live agent eval) validates the aggregate and requires the
# eval dataset there — stripping it makes Tier 3 skip → coverage invalid → gate block.
STRIP_FROM_AGGREGATE: set[str] = set()
# The NVSkills pipeline can generate these files directly in the aggregate for
# native skills. Preserve those files, excluding them from freshness checks.
# Components registered in components.d mirror the source's artifacts instead,
# as NVIDIA/skills does when copying its catalog into plugins.
# Matched at the skill-root only.
AGGREGATE_ONLY_ARTIFACTS = {"skill.oms.sig", "BENCHMARK.md", "skill-card.md"}


def _excluded(path: Path) -> bool:
    return any(seg in EXCLUDE_SEGMENTS for seg in path.parts)


def discover_source_skills() -> dict[str, Path]:
    """Map skill name -> source dir. A skill is a SKILL.md dir with no
    descendant SKILL.md dir (containers/index skills are excluded)."""
    candidates: list[Path] = []
    for root in SOURCE_ROOTS:
        root_path = REPO / root
        if not root_path.exists():
            continue
        for skill_md in root_path.rglob("SKILL.md"):
            rel = skill_md.relative_to(REPO)
            if _excluded(rel.parent) or _excluded(rel):
                continue
            candidates.append(skill_md.parent)

    # Drop containers: a candidate that is an ancestor of another candidate.
    skills: dict[str, Path] = {}
    for c in candidates:
        if any(other != c and c in other.parents for other in candidates):
            continue  # container / index skill, not distributable
        if c.name in skills:
            raise SystemExit(f"ERROR: duplicate skill name '{c.name}': "
                             f"{skills[c.name]} vs {c}")
        skills[c.name] = c
    return skills


def config_skill_names() -> list[str]:
    data = json.loads(CONFIG.read_text())
    names: list[str] = []
    for group in data.get("groupings", []):
        names.extend(group.get("skills", []))
    names.extend(data.get("notGrouped", []) if isinstance(data.get("notGrouped"), list) else [])
    return names


def _file_map(root: Path, strip_top: set[str],
              aggregate_only: set[str] | None = None) -> dict[str, str]:
    """relpath -> sha256, with an optional skill-root artifact exclusion filter."""
    out: dict[str, str] = {}
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] in strip_top:
            continue
        if any(part in JUNK for part in rel.parts):
            continue
        if aggregate_only is not None and str(rel) in aggregate_only:
            continue
        out[str(rel)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def source_artifact_roots() -> tuple[Path, ...]:
    """Read upstream-owned catalog directories from the existing registry."""
    # Keep discovery usable by the offline scanner without this CLI dependency.
    try:
        import yaml
    except ImportError as exc:
        raise SystemExit("Install sync dependencies first: python -m pip install "
                         "-r scripts/requirements-plugin-sync.txt") from exc

    roots = []
    for manifest in sorted((REPO / "components.d").glob("*.yml")):
        component = yaml.safe_load(manifest.read_text())
        for skill in component.get("skills", []):
            root = (REPO / skill["catalog_dir"]).resolve()
            if root == REPO.resolve() or not root.is_relative_to(REPO.resolve()):
                raise SystemExit(f"ERROR: {manifest}: catalog_dir must be inside the repository")
            roots.append(root)
    return tuple(roots)


def source_owns_artifacts(source_dir: Path, roots: tuple[Path, ...]) -> bool:
    return any(source_dir == root or root in source_dir.parents for root in roots)


def compare(source_dir: Path, payload_dir: Path, source_artifacts: bool = False) -> list[str]:
    """Return list of human-readable differences (empty == in sync)."""
    if not payload_dir.exists():
        return ["missing from aggregate payload entirely"]
    aggregate_only = set() if source_artifacts else AGGREGATE_ONLY_ARTIFACTS
    src = _file_map(source_dir, STRIP_FROM_AGGREGATE, aggregate_only)
    dst = _file_map(payload_dir, set(), aggregate_only)
    diffs = []
    for rel in sorted(set(src) - set(dst)):
        diffs.append(f"missing in payload: {rel}")
    for rel in sorted(set(dst) - set(src)):
        diffs.append(f"extra in payload:   {rel}")
    for rel in sorted(set(src) & set(dst)):
        if src[rel] != dst[rel]:
            diffs.append(f"content differs:    {rel}")
    return diffs


def compatibility_symlink_problem() -> str | None:
    """Return an error when the temporary ``plugins -> skills`` link drifts."""
    if not LEGACY_PLUGINS.is_symlink():
        return "`plugins` must remain a symlink to `skills` during the migration"
    if LEGACY_PLUGINS.resolve() != SKILLS_ROOT.resolve():
        return ("`plugins` compatibility symlink resolves to "
                f"`{LEGACY_PLUGINS.resolve()}`, expected `{SKILLS_ROOT.resolve()}`")
    return None


def studio_runtime_files(source: Path) -> set[Path]:
    """Installed files only; frontend host sources are already bundled in HTML."""
    files = {Path(name) for name in (
        'README.md', 'start_server', 'requirements.txt', 'editor-requirements.txt',
        'assets/studio-upstream.html', 'assets/studio-upstream.provenance.json',
        'assets/studio-upstream.NOTICES.txt', 'assets/STUDIO_LICENSE.md',
    )}
    for pattern in ('scripts/*.py', 'scripts/*.json', 'scripts/*.lock'):
        files.update(p.relative_to(source) for p in source.glob(pattern))
    files.discard(Path('scripts/preview.py'))
    return files


def sync_studio_runtime(write_files: bool) -> list[str]:
    """Ship runtime files and attribution, excluding build/development material."""
    src = REPO / 'integrations' / 'atomworks-studio'
    dst = AGGREGATE_ROOT / 'atomworks-studio'
    files = studio_runtime_files(src)
    if write_files:
        if dst.exists():
            shutil.rmtree(dst)
        for relative in sorted(files):
            target = dst / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / relative, target)
        return []
    expected = {str(p): hashlib.sha256((src / p).read_bytes()).hexdigest() for p in files}
    actual = _file_map(dst, set())
    differences = [f'missing in payload: {p}' for p in sorted(expected.keys() - actual.keys())]
    differences += [f'extra in payload: {p}' for p in sorted(actual.keys() - expected.keys())]
    differences += [f'content differs: {p}' for p in sorted(expected.keys() & actual.keys())
                    if expected[p] != actual[p]]
    return ['[studio runtime] ' + d for d in differences]


ROOT_NOTICES = ("LICENSE", "LICENSE-APACHE-2.0", "LICENSE-CC-BY-4.0", "LICENSE-RFD4-BSD-3-CLAUSE", "NOTICE")


def sync_root_notices(write_files: bool) -> list[str]:
    problems = []
    for name in ROOT_NOTICES:
        source, target = REPO / name, AGGREGATE_ROOT / name
        if write_files:
            shutil.copy2(source, target)
        elif not target.is_file() or source.read_bytes() != target.read_bytes():
            problems.append(f"[root notice] missing or stale {name}")
    return problems


def check() -> int:
    artifact_roots = source_artifact_roots()
    source = discover_source_skills()
    listed = config_skill_names()
    listed_set = set(listed)
    payload_dirs = ({p.name for p in AGGREGATE_SKILLS.iterdir() if p.is_dir()}
                    if AGGREGATE_SKILLS.exists() else set())

    problems: list[str] = []

    symlink_problem = compatibility_symlink_problem()
    if symlink_problem:
        problems.append(f"[compatibility] {symlink_problem}")

    # 1. Coverage: source skills missing from skills.sh.json
    missing_cfg = sorted(set(source) - listed_set)
    for name in missing_cfg:
        problems.append(f"[coverage] source skill '{name}' ({source[name].relative_to(REPO)}) "
                        f"is NOT listed in skills.sh.json")

    # 2. Stale config: listed names with no source skill
    for name in sorted(listed_set - set(source)):
        problems.append(f"[stale-config] skills.sh.json lists '{name}' but no source skill exists")

    # 3. Orphan payload: payload folders not listed in config
    for name in sorted(payload_dirs - listed_set):
        problems.append(f"[orphan] aggregate payload has '{name}' but it is not in skills.sh.json")

    # 4. Freshness: each listed+existing skill must match source exactly
    for name in listed:
        if name not in source:
            continue  # already reported as stale-config
        diffs = compare(source[name], AGGREGATE_SKILLS / name,
                        source_owns_artifacts(source[name], artifact_roots))
        for d in diffs:
            problems.append(f"[freshness] {name}: {d}")

    problems.extend(sync_studio_runtime(False))
    problems.extend(sync_root_notices(False))

    if problems:
        print("Aggregate sync check FAILED:\n")
        for p in problems:
            print(f"  - {p}")
        print("\nFix:")
        if missing_cfg:
            print("  * Add the [coverage] skills to a grouping in skills.sh.json (pick the right group).")
        print("  * Then run:  python scripts/plugin_sync.py --write   (and commit the result)")
        return 1

    print(f"Aggregate sync OK — {len(listed)} skills, payload matches source.")
    return 0


def write() -> int:
    symlink_problem = compatibility_symlink_problem()
    if symlink_problem:
        raise SystemExit(f"ERROR: {symlink_problem}")

    artifact_roots = source_artifact_roots()
    source = discover_source_skills()
    listed = config_skill_names()
    listed_set = set(listed)
    AGGREGATE_SKILLS.mkdir(parents=True, exist_ok=True)

    def _ignore(_dir, names):
        return {n for n in names if n in STRIP_FROM_AGGREGATE or n in JUNK}

    rebuilt = 0
    for name in listed:
        src = source.get(name)
        if src is None:
            print(f"  ! skip '{name}': listed in skills.sh.json but no source skill found")
            continue
        dst = AGGREGATE_SKILLS / name
        # Registered components mirror their catalog files, including removals.
        # Native skills retain the aggregate signing service's artifacts.
        preserved: dict[str, bytes] = {}
        if dst.exists():
            for art in AGGREGATE_ONLY_ARTIFACTS:
                ap = dst / art
                if ap.is_file() and not source_owns_artifacts(src, artifact_roots):
                    preserved[art] = ap.read_bytes()
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=_ignore)
        for art, data in preserved.items():
            (dst / art).write_bytes(data)
        rebuilt += 1

    # Remove aggregate folders no longer listed.
    removed = 0
    for p in list(AGGREGATE_SKILLS.iterdir()):
        if p.is_dir() and p.name not in listed_set:
            shutil.rmtree(p)
            removed += 1
            print(f"  - removed orphan aggregate skill: {p.name}")

    sync_studio_runtime(True)
    sync_root_notices(True)

    print(f"Rebuilt {rebuilt} skill(s) in the aggregate; removed {removed} orphan(s).")

    uncovered = sorted(set(source) - listed_set)
    if uncovered:
        print("\nNOTE: these source skills are NOT in skills.sh.json and were "
              "therefore NOT added to the aggregate:")
        for name in uncovered:
            print(f"  - {name} ({source[name].relative_to(REPO)})")
        print("Add them to a grouping in skills.sh.json (a human choice), then re-run --write.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="verify sync; non-zero exit if out of sync")
    g.add_argument("--write", action="store_true",
                   help="rebuild the aggregate payload from source + skills.sh.json")
    args = ap.parse_args()
    return check() if args.check else write()


if __name__ == "__main__":
    sys.exit(main())
