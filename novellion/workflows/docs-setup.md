# Docs setup

Help the author keep their world somewhere they can find it, in a shape the other workflows can read. The right structure is the smallest one that fits the world; start small and grow it.

## When to use

- Starting a new world, or moving an existing one into notes.
- "How should I organize my lore?", "my notes are a mess", "set up my Obsidian vault for this world".
- After a quick build, to decide where the world bible lives.

## Steps

1. **Ask how they work and how big the world is.** Where do they write now (chat, Obsidian, Notion or Google Docs, a plain folder, git)? Roughly how many notes or pages? Is anyone else reading or editing it? Ask only what isn't already clear.
2. **Suggest a storage setup:**
    - **Chat only:** nothing saved but a Canon Ledger block. At the end of each session, offer to print the ledger so the author can paste it in next time. Good for trying out an idea.
    - **Notes folder or Obsidian vault:** one markdown file per entry with frontmatter, linked with wikilinks. The links are the world's knowledge graph, and the checker scripts can read it. The recommended setup for most worlds.
    - **Git repo:** the folder setup plus version history, so retcons can be undone. GitHub or any other host is optional.

    Notion and Google Docs work too: keep one page per entry, the same fields as a small table at the top of each page, and links between pages. The scripts can't read them, so audits are done by reading.
3. **Suggest a structure sized to the world:**
    - **Small (under about 30 notes):** one folder, or one document with a section per fundamental. World core and Canon Ledger at the top.
    - **Medium (about 30 to 200 notes):** a few folders: `00 Core` (world core, Canon Ledger, index), `Places`, `Peoples`, `Systems`, `History`, `Characters`, `Archive`.
    - **Large (200+ notes, or several people):** a full numbered tree, adapted to the world: `00_OVERVIEW`, `01_FOUNDATIONS`, `02_GEOGRAPHY`, `03_CIVILIZATIONS`, `04_HISTORY`, `05_SYSTEMS`, `06_BIOLOGY`, `07_CHARACTERS`, `08_NARRATIVE`, `09_DECISION_LOG`, `10_OPEN_QUESTIONS`, `11_ARCHIVE`. Drop folders the world doesn't need; a science-fiction world and a medieval one won't share a tree.
4. **Set up the templates.** Copy in [the world core](../templates/world-core.md) (`world-core.md`), [the Canon Ledger](../templates/canon-ledger.md) (`canon-ledger.md`) and [the entry template](../templates/entry.md) (`entry.md`). Every entry's frontmatter carries at least these five fields:
    - `status`: Canon, Provisional, Proposed or Deprecated
    - `type`: place, person, people, faction, event, system, species, item, concept…
    - `aliases`: other names, so links and name checks find the entry
    - `related`: wikilinks to connected entries
    - `updated`: the date of the last real change

    People get `born` and `died`; events and reigns get `start`, `end` and `participants`, so the timeline check can read them. Years are whole numbers in the world's calendar.
5. **Obsidian specifics.** The frontmatter fields show up as Properties. Obsidian follows a `[[link]]` by the note's **file name**, so name each file after its entry (`Salt Wardens.md`, not `salt-wardens.md`). Aliases help search and link suggestions; picking one writes `[[File name|Alias]]`. Link generously: a note nothing links to is hard to find later. Keep `.obsidian/` settings out of anything you share. Images can live in an attachments folder; the checkers ignore non-markdown files.
6. **Sort messy notes.** If the author has existing notes, read them, propose where each one goes and what it should be called, and list conflicts (two notes that disagree, duplicates, notes that mix several topics) as numbered questions. Move or rename nothing until the author approves the plan. In the plan, propose a label for each note: Canon for what the author confirms is settled, Provisional for the rest. Labels change only when the author approves the plan.
7. **Suggest a routine.** A fast one: capture ideas in chat or a scratch note; file them into entries at natural checkpoints; update the Canon Ledger with each decision; run an audit once a month or before sharing the world.

## Depth

- **Quick:** one recommended setup and structure in a few lines.
- **Standard (default):** steps 1 to 5 and 7, with the folder tree written out.
- **Deep:** Standard plus sorting the author's existing notes (step 6).
- **Exhaustive:** Deep plus an audit of the sorted world.

## Output

- The recommended storage setup and folder structure, written out as a tree.
- The three templates, ready to copy, and the five frontmatter fields explained.
- For messy notes: a sorting plan (note → new place and name) and the numbered conflicts.
- A short routine the author can follow.

## Never

- Move, rename, merge or delete the author's notes before they approve the plan.
- Force the large tree on a small world.
- Promise that the checker scripts can read formats they can't (Notion, Google Docs, Word).
- Mark the author's old notes Canon without asking.
