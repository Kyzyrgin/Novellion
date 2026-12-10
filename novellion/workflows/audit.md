# Audit

A health check of a whole world or one folder of it. The audit finds problems and proposes fixes; it changes nothing until the author approves each fix.

## When to use

- "Check my lore", "find contradictions", "is my world consistent?", "what am I missing?"
- Before sharing or publishing a world, after a big retcon, or as a monthly routine.
- Gap finding ("what should I work on next?") is part of the audit.

## Steps

1. **Set the scope.** Confirm what's being audited (the whole world, one folder, one region or era) and where the canon lives: a folder of notes, an Obsidian vault, a pasted document or the chat.
2. **Run the scripts when code can run** and the world is a folder of markdown notes. They live in `scripts/` next to this skill's SKILL.md and need only Python:
    - `python <skill folder>/scripts/check_names.py <world folder>`: names that clash or nearly clash.
    - `python <skill folder>/scripts/check_links.py <world folder>`: broken links, orphan entries, links to Deprecated entries.
    - `python <skill folder>/scripts/check_timeline.py <world folder>`: deaths before births, events that end before they start, participants who aren't alive yet or anymore. It reads the `born`, `died`, `start`, `end` and `participants` fields.

    Each prints one line per finding (`ERROR`, `WARNING` or `INFO`, then the file and the message). Treat the output as leads to confirm by reading: a near-clash may be deliberate. If code can't run, do these checks by reading.
3. **Read for what scripts can't catch:**
    - Contradictions between entries: a rule stated one way and used another; two entries that disagree on a fact.
    - Duplicate concepts under different names.
    - Stale "not decided yet" lines that later entries have settled.
    - Deprecated ideas still used in prose.
    - Label problems: AI suggestions marked Canon with no recorded decision; Canon decisions missing from the Canon Ledger.
    - Rules that behave differently from scene to scene.
4. **Find the gaps.** Walk the fundamentals order (rules of reality, land, life and ecology, technology and magic, economy, politics, cultures and religion, places, history, language, stories). For each, note what's missing or undecided that other entries depend on. Recommend what to settle next, and why.
5. **At Deep or Exhaustive depth, run the [lenses](../lenses.md)** that fit the world (usually Historian, Geographer and ecologist, Economist and Political analyst) as separate passes.
6. **Write the report** (see Output), numbered and sorted by severity. Each finding gives where it is (files and short quotes), why it matters, and fix options marked **Proposed**: the canon change first, an in-world explanation second.
7. **Wait for the author's decisions.** Apply only the fixes the author approves, then record them in the [Canon Ledger](../templates/canon-ledger.md) as numbered decisions.

## Depth

- **Quick:** the scripts (or a read-through) and the five most serious findings.
- **Standard (default):** every check in steps 2 to 4.
- **Deep:** Standard plus lens passes.
- **Exhaustive:** Deep plus a Lorebreaker round on the system or rule that strains most.

## Output

```markdown
# Audit: <world or folder>
Scope: <what was checked> · Depth: <level> · Scripts: <ran / not available>

### Critical (canon contradicts itself)
1. <short name>. Where: <files and quotes>. Why it matters: <one or two lines>.
   Fixes (Proposed): a. Canon change: … b. In-world explanation: …

### Major (timelines, name clashes, broken links, rules used inconsistently)
2. …

### Minor (orphans, stale lines, labels, tidying)
3. …

### Gaps
4. <what's missing> — settle next because <reason>.

Verdict: <one line, e.g. "Solid core, 2 contradictions to settle before writing more">.
```

End with the numbered findings the author should decide first, so short answers like "1 a, 2 b" map cleanly.

## Never

- Edit, rename, move or delete anything before the author approves that fix.
- Report script output as fact without checking it.
- Delete a Deprecated entry; it keeps its pointer to what replaced it.
- Resolve a contradiction silently, or pick a side for the author.
- Call a gap a flaw. Unwritten isn't wrong.
