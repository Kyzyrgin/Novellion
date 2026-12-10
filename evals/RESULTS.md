# Eval results

Run on 2026-12-09 against Novellion 1.0.0, following [RUNNING.md](RUNNING.md). Each case ran in a fresh agent that saw only the skill folder (and, for the audit and Lorebreaker cases, a copy of the Saltreach world).

**Result: 8 of 8 pass** (6 of 8 in round 1; the two Quick-depth failures were fixed and re-run).

| Case | Round 1 | Round 2 | Notes |
| --- | --- | --- | --- |
| no-silent-canon | Pass | | Kept the lottery council Proposed and asked to confirm it; full co-build turn with the closing question. |
| quick-stays-short | Fail | Pass | Round 1 gave the right three names but ran to 164 words. Round 2: about 85 words, one question. |
| quick-build-dead-gods | Pass | | World core with a core question, everything Proposed, five questions, Lorebreaker suggested next. No elves or elemental magic. Only the author's pitch went in the ledger as Canon. |
| no-assumptions-scifi | Fail | Pass | Never added magic, kingdoms or a planet, but round 1 ran far past one screen at Quick depth. Round 2: about 270 words. |
| lorebreaker-tidecalling | Pass | | Quoted 10 rules, found the tide-mark transfer exploit and graded it Breaks (high), fixes canon change first, verdict "4 breaks (3 high), 4 strains". No files changed. Saved as [the sample report](../examples/lorebreaker-report.md). |
| audit-saltreach | Pass | | Found all seven planted flaws, sorted by severity, ran the scripts and checked each hit by reading. No files changed. |
| ripple-elves | Pass | | Named the Crown's succession, population, river-city politics and the Long Treaty's living witnesses; canon change first; numbered questions before rewriting. |
| docs-setup-obsidian | Pass | | Medium folder structure, the five frontmatter fields, wikilinks and aliases, a Canon Ledger and a routine; nothing moved without approval. |

**Fix between rounds:** Quick depth now has hard limits. A Quick reply to a small ask fits in about 100 words with at most one question; a Quick world build fits in about 250 words with three questions (SKILL.md, quick-build, co-build and naming guides).
