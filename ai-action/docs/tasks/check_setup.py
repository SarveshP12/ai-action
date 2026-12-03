#!/usr/bin/env python3
"""Validate the AI ACTION Claude Code setup and task docs.

Run from anywhere:  python ai-action/docs/tasks/check_setup.py
Exit code 0 = all checks pass, 1 = at least one failure. Warnings never fail the run.
Stdlib only (PyYAML used if installed, with a small fallback parser).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # ai-action/
DOCS = ROOT / "docs"
TASKS = DOCS / "tasks"

TEMPLATE_HEADINGS = [
    "1. Header", "2. Summary", "3. Why this matters", "4. User stories / flows",
    "5. Scope / Out of scope", "6. Technical design", "7. Implementation steps",
    "8. Acceptance criteria", "9. Test plan", "10. Verification / demo steps",
    "11. Safety, privacy & GDPR notes", "12. Ponytail guidance",
    "13. Skills to load / Agent to review", "14. Risks / open questions / decisions needed",
    "15. Definition of done",
]
PHASE_DIRS = ["phase-1-foundations", "phase-2-student-hub-chatbot",
              "phase-3-staff-pat-exec", "phase-4-safety-deploy-demo"]
PONYTAIL_SKILLS = ["ponytail", "ponytail-review", "ponytail-help", "ponytail-audit", "ponytail-debt"]
WRITE_CAPABLE_AGENTS = {"test-writer"}  # every other agent must be read-only (no Edit/Write)
MIN_LINES = 150

failures: list[str] = []
warnings: list[str] = []
passes: list[str] = []


def check(ok: bool, msg: str) -> None:
    (passes if ok else failures).append(msg)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None
    raw = m.group(1)
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(raw)
        return data if isinstance(data, dict) else None
    except ImportError:
        data, key = {}, None
        for line in raw.splitlines():
            km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
            if km:
                key, val = km.group(1), km.group(2).strip()
                data[key] = "" if val in (">", "|", ">-", "|-") else val
            elif key and line.startswith((" ", "\t")):
                data[key] = (str(data[key]) + " " + line.strip()).strip()
        return data
    except Exception:
        return None


# 1. Skills and agents frontmatter ------------------------------------------------------------
skill_files = sorted(ROOT.glob("**/.claude/skills/*/SKILL.md"))
check(bool(skill_files), f"found {len(skill_files)} SKILL.md files")
for f in skill_files:
    fm = frontmatter(f)
    ok = bool(fm and fm.get("name") and fm.get("description"))
    check(ok, f"skill frontmatter name+description: {rel(f)}")

agent_files = sorted((ROOT / ".claude" / "agents").glob("*.md"))
check(len(agent_files) == 12, f"12 agent files present (found {len(agent_files)})")
for f in agent_files:
    fm = frontmatter(f) or {}
    check(bool(fm.get("name") and fm.get("description")), f"agent frontmatter name+description: {rel(f)}")
    tools = fm.get("tools", "")
    tools_list = [t.strip() for t in (tools if isinstance(tools, list) else str(tools).split(","))]
    if fm.get("name") not in WRITE_CAPABLE_AGENTS:
        check(not {"Edit", "Write", "NotebookEdit"} & set(tools_list),
              f"read-only agent has no Edit/Write: {fm.get('name')}")

# 2. Ponytail skills --------------------------------------------------------------------------
for s in PONYTAIL_SKILLS:
    check((ROOT / ".claude" / "skills" / s / "SKILL.md").is_file(), f"Ponytail skill present: .claude/skills/{s}")

# 3. Requirements -> traceability -------------------------------------------------------------
req_text = (DOCS / "requirements-index.md").read_text(encoding="utf-8")
req_ids = re.findall(r"^\|\s*([A-Z]+-?\d+[a-z]?|J\d+b?)\s*\|", req_text, re.M)
req_ids = [r for r in req_ids if r != "ID"]
trace_text = (TASKS / "traceability.md").read_text(encoding="utf-8")
check(len(req_ids) > 50, f"requirements index parsed ({len(req_ids)} IDs)")
missing = [r for r in req_ids if not re.search(rf"(?<![\w-]){re.escape(r)}(?![\w-])", trace_text)]
check(not missing, f"every requirement ID appears in traceability.md (missing: {missing or 'none'})")
for chk in [r for r in req_ids if r.startswith("CHK-")]:
    row = re.search(rf"^\|\s*{chk}[^|]*\|[^|]*\|([^|]*)\|([^|]*)\|", trace_text, re.M)
    check(bool(row and re.search(r"T-\d{3}", row.group(1)) and row.group(2).strip()),
          f"{chk} maps to tasks with a demo proof")

# 4. Phase and task READMEs -------------------------------------------------------------------
for p in PHASE_DIRS:
    check((TASKS / p / "README.md").is_file(), f"phase README present: {p}")

task_dirs = sorted(d for p in PHASE_DIRS for d in (TASKS / p).glob("T-[0-9][0-9][0-9]-*") if d.is_dir())
check(len(task_dirs) > 0, f"found {len(task_dirs)} task folders")
task_ids = {d.name[:5]: d for d in task_dirs}
deps: dict[str, set[str]] = {}

for d in task_dirs:
    readme = d / "README.md"
    tid = d.name[:5]
    if not readme.is_file():
        check(False, f"{tid}: README.md exists")
        continue
    text = readme.read_text(encoding="utf-8")
    lines = text.splitlines()
    # headings in order, each with content
    positions = []
    for h in TEMPLATE_HEADINGS:
        m = re.search(rf"^##\s+{re.escape(h)}\s*$", text, re.M)
        positions.append(m.start() if m else -1)
    absent = [h for h, pos in zip(TEMPLATE_HEADINGS, positions) if pos < 0]
    check(not absent, f"{tid}: all 15 template headings present (missing: {absent or 'none'})")
    if not absent:
        check(positions == sorted(positions), f"{tid}: headings in template order")
        bounds = positions + [len(text)]
        empty = []
        for i, h in enumerate(TEMPLATE_HEADINGS):
            body = text[bounds[i]:bounds[i + 1]].split("\n", 1)[1] if "\n" in text[bounds[i]:bounds[i + 1]] else ""
            if len(re.sub(r"\s|#|-|\|", "", body)) < 20:
                empty.append(h)
            if not h.startswith("14.") and re.search(r"\bTBD\b", body):
                failures.append(f"{tid}: 'TBD' found outside section 14 (in '{h}')")
        check(not empty, f"{tid}: every section has content (empty: {empty or 'none'})")
        tech = text[positions[5]:positions[6]]
        if "/api/v1/" in tech and "```json" not in tech:
            failures.append(f"{tid}: API contract has endpoints but no JSON request/response examples")
        if "```mermaid" not in text:
            warnings.append(f"{tid}: no Mermaid diagram (required if the task has a multi-step flow)")
        steps = text[positions[6]:positions[7]]
        if not re.search(r"`(backend|frontend|docs|ci|e2e|\.claude)/[^`]+`", steps):
            failures.append(f"{tid}: Implementation steps name no concrete file paths")
        if not re.search(r"\*\*AC\d+", text[positions[7]:positions[8]]):
            failures.append(f"{tid}: no numbered acceptance criteria (**AC1:** ...)")
    if len(lines) < MIN_LINES:
        warnings.append(f"{tid}: {len(lines)} lines, too thin, expand (< {MIN_LINES})")
    # dependencies from the header table
    m = re.search(r"^\|\s*Depends on\s*\|(.*)\|\s*$", text, re.M)
    deps[tid] = set(re.findall(r"T-\d{3}", m.group(1))) if m else set()
    if not m:
        failures.append(f"{tid}: header table has no 'Depends on' row")
    if "ponytail" not in text[text.find("## 13."):] if "## 13." in text else True:
        warnings.append(f"{tid}: 'ponytail' not listed in Skills to load")

# 5. Dependency graph: known IDs, no cycles, matches board ---------------------------------------
for tid, ds in deps.items():
    unknown = ds - set(task_ids)
    check(not unknown, f"{tid}: dependencies reference existing tasks (unknown: {sorted(unknown) or 'none'})")

WHITE, GREY, BLACK = 0, 1, 2
color = {t: WHITE for t in deps}
cycle: list[str] = []


def dfs(n: str, stack: list[str]) -> bool:
    color[n] = GREY
    for m in deps.get(n, ()):
        if m not in color:
            continue
        if color[m] == GREY:
            cycle.extend(stack + [n, m])
            return True
        if color[m] == WHITE and dfs(m, stack + [n]):
            return True
    color[n] = BLACK
    return False


has_cycle = any(color[t] == WHITE and dfs(t, []) for t in list(deps))
check(not has_cycle, f"task dependency graph has no cycles{' (cycle: ' + ' -> '.join(cycle) + ')' if has_cycle else ''}")

board = (TASKS / "README.md").read_text(encoding="utf-8")
board_rows = re.findall(r"^\|\s*\[(T-\d{3})\]\(([^)]+)\)\s*\|[^|]*\|[^|]*\|\s*(P\d)\s*\|([^|]*)\|", board, re.M)
board_ids = {r[0] for r in board_rows}
check(board_ids == set(task_ids), f"board lists exactly the task folders (board-only: {sorted(board_ids - set(task_ids)) or 'none'}, folder-only: {sorted(set(task_ids) - board_ids) or 'none'})")
for tid, link, _prio, dep_cell in board_rows:
    check((TASKS / link).is_file(), f"board link resolves: {tid} -> {link}")
    if tid in deps:
        bdeps = set(re.findall(r"T-\d{3}", dep_cell))
        if bdeps != deps[tid]:
            failures.append(f"{tid}: board deps {sorted(bdeps)} != README deps {sorted(deps[tid])}")

# P0 tasks must be scheduled on or before 7 Dec in the day plan
plan = board.split("## Day-by-day plan", 1)[-1].split("## Cut line", 1)[0]
for tid, _link, prio, _d in board_rows:
    if prio == "P0":
        row = next((ln for ln in plan.splitlines() if tid in ln), None)
        check(bool(row) and "Mon 8 Dec" not in (row or ""), f"P0 {tid} is scheduled in the 3–7 Dec plan")

# 6. Report ----------------------------------------------------------------------------------
print(f"AI ACTION setup check: {ROOT}")
print(f"  skills: {len(skill_files)}  agents: {len(agent_files)}  tasks: {len(task_dirs)}  requirements: {len(req_ids)}")
print(f"  PASS: {len(passes)}  FAIL: {len(failures)}  WARN: {len(warnings)}")
for w in warnings:
    print(f"  WARN  {w}")
for f in failures:
    print(f"  FAIL  {f}")
print("RESULT:", "PASS" if not failures else "FAIL")
sys.exit(0 if not failures else 1)
