<p align="center"><img src="assets/banner.gif" width="100%" alt="NOVELLION written in glowing symbols. Three claw marks tear it apart, then the symbols fly back and rebuild it. Tear it down. Build it up."></p>

<img src="assets/lion.png" align="right" width="240" alt="A lion looking up, drawn in glowing symbols.">

# Novellion

**Tear it down. Build it up.**

Novellion is a free, open-source AI skill for worldbuilding. It helps you build a fictional world (for a novel, a game, a tabletop campaign or an AI roleplay app) and then tries to break it before your readers or players do. You stay the author: the AI suggests, asks and stress-tests, but nothing becomes canon until you say yes.

It works in Claude (the app and Claude Code) and in any AI tool that reads the Agent Skills format: a folder with a `SKILL.md` in it.

## Why "Novellion"

**Novel**, for stories and the worlds they live in. **Lion**, for how it works: tear a world down, build it back up, and leave it great and well structured.

## Lorebreaker: it tries to break your world

Point Lorebreaker at any part of a world and it attacks it the way a min-maxer, a desperate ruler or a criminal would. Here it is on **Tidecalling**, the magic system of [Saltreach](examples/saltreach), a demo world in this repo. Callers borrow strength from the tide and pay in days of their life. An excerpt from a real run:

> **The cost can be handed to someone else: Breaks (high)**
>
> Scenario: A Varenholt caller makes 40 calls at a spring high tide. Before low water she takes a bonded servant's hand and passes the mark to him (R8). Low tide takes 40 days "from whoever bears the mark" (R7), so the servant pays. Afterwards the servant is held still and the mark comes back to her (R8). She never ages.
>
> Why it breaks: the pitch says "everyone who uses it pays in years of their life," and R1 says it "costs the caller's age." As written, only the poor pay, and a cost the powerful can dodge isn't a cost.
>
> Fixes (Proposed):
> a. Canon change: the debt stays with whoever made the calls, wherever the mark goes. Or: a mark can't pass while it carries unpaid debt.
> b. In-world: carrying someone else's mark through a low tide is a hanging offence, and a mark darkens while it carries debt, so Wardens can spot it.
> c. Lean into it. This is Pillar 1 ("debts get passed down") made literal. Make carrying a mark through low tide a legal, paid trade, with bearers who sell their years.
>
> **Verdict:** The core is strong and very much this world's own, but as written the cost can be dodged, the Wardens' lock doesn't lock, and the queen can't call: 4 breaks (3 high), 4 strains.

It changed nothing. Every fix waits for the author's call. Read [the full report](examples/lorebreaker-report.md).

## What it does

- **Co-build:** build your world step by step. Honest reactions, the ripple effects of each idea, and numbered questions with a suggested answer, so you can reply "1 yes, 2 b".
- **Quick build:** turn a one-line pitch into a structured world bible: a world core, rules of reality, land, peoples, systems, history and key figures. Everything is marked Proposed for you to accept or change.
- **Lorebreaker stress test:** point at a power system, an economy, a government or an event, and it attacks it from every angle, then reports what **Breaks**, what **Strains** and what **Holds**, with fixes.
- **Audit:** checks your lore for contradictions, timeline errors, clashing names, broken links and gaps, and tells you what to settle next.
- **Docs setup:** helps you organize your notes (Obsidian, a plain folder, Notion or Google Docs, or git) with templates and a Canon Ledger.

## Install

### Claude app (web, desktop, mobile)

1. Download `novellion.zip` from the [latest release](https://github.com/Kyzyrgin/novellion/releases/latest).
2. In Claude, open **Plugins** in the sidebar (or go to claude.ai/plugins), select **Add**, then **Upload plugin**, and upload the zip. If your sidebar still shows **Customize**, go to **Customize > Skills** instead, select **+**, then **Create skill** and **Upload a skill**.
3. Skills need code execution turned on. Make sure Novellion is on, then ask Claude about your world. Anthropic's guide has the details: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

```bash
git clone https://github.com/Kyzyrgin/novellion.git
mkdir -p ~/.claude/skills && cp -r novellion/novellion ~/.claude/skills/
```

To install it for one project only, run `mkdir -p .claude/skills && cp -r novellion/novellion .claude/skills/` from that project's folder instead.

### Other AI tools

Copy the `novellion/` folder into your tool's skills directory. It's plain Markdown, plus three optional Python scripts.

### Build the zip yourself

From a clone of this repo:

```bash
git archive --format=zip -o novellion.zip HEAD novellion
```

This zips only the skill's tracked files. The zip must contain the `novellion/` folder itself at its top level, not loose files.

## Try it

- "Build me a world: a city that drifts on the back of a sleeping leviathan."
- "Run Lorebreaker on my magic system: [paste your rules]."
- "Audit my world. The notes are in this folder."
- "Quick: five names for a river-trading clan."
- "My lore is 80 messy notes in Obsidian. Help me organize it."

## How canon works

Every idea carries one of four labels:

| Label | Meaning | Who sets it |
| --- | --- | --- |
| Canon | Settled by you | You |
| Provisional | Accepted for now, may still change | You |
| Proposed | The AI's suggestion, waiting for your decision | The AI |
| Deprecated | Replaced or dropped, kept with a pointer to what replaced it | You |

Silence is not approval: an AI idea stays Proposed until you say yes. Decisions go in a numbered Canon Ledger, so "see decision 14" always means the same thing.

You also pick how deep it goes: **Quick** (a few lines), **Standard** (a full entry), **Deep** (every angle) or **Exhaustive** (tested over several rounds).

## Optional scripts

If your world lives in a folder of Markdown notes (an Obsidian vault works), three standard-library Python scripts check it. The AI runs them during an audit when it can run code, and you can run them yourself:

```bash
python novellion/scripts/check_names.py path/to/world      # names that clash or nearly clash
python novellion/scripts/check_links.py path/to/world      # broken links, orphans, links to Deprecated entries
python novellion/scripts/check_timeline.py path/to/world   # deaths before births, impossible dates
```

They read the frontmatter fields `status`, `type`, `aliases`, `related` and `updated`, plus `born`, `died`, `start`, `end` and `participants` for dates. Try them on the demo world in [`examples/saltreach`](examples/saltreach).

## Tested

Every release is checked by [eight behavior tests](evals/cases.json), each run by a fresh AI that sees only the skill. They check that it never turns its own ideas into canon, that Quick answers stay short, that it doesn't assume magic or kingdoms, that a ripple check catches what a change breaks, and that the audit and Lorebreaker find the [flaws planted in Saltreach](examples/saltreach). Current result: **8 of 8 pass** ([details](evals/RESULTS.md)).

## Roadmap

- **v1.1, Story:** narrative and quests, a play-forward workflow for what-if consequences, and one event told from several peoples' viewpoints.
- **v1.2, Visuals and exports:** art direction and image prompts drawn from canon; exports to JSON, character cards for roleplay apps, and data for game engines.
- **v2.0, Power tools:** a Claude Code plugin with slash commands and parallel reviewers, constructed languages, and managing several worlds at once.

## Contributing

Issues and pull requests are welcome, especially new stress-test angles, modules for genres Novellion handles thinly, and reports of the AI breaking its own rules. Run the tests with `python -m pytest` (Python 3.10+).

## License

[MIT](LICENSE) © 2026 Lamar Henry (Kyzyrgin)

The lion is symbol art made from a photo by Vineeth Vinod on [Unsplash](https://unsplash.com/photos/5heNPFNzHR8). The title font is Cinzel Decorative (SIL Open Font License). See [art/](art/README.md).
