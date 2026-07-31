---
name: related-notes
description: Find semantically related notes for a given note. Use when user says "find related", "similar notes", "what's related to this", "related notes".
user-invocable: true
argument-hint: <note-path>
allowed-tools: Bash(qmd:*), Bash(PATH=*qmd:*), Read
---

# Related Notes Skill

Find semantically related notes for a given note using QMD hybrid search.

## What It Does

- Reads the target note's title and opening content
- Constructs a semantic query from the note's topic
- Searches the astro collections for related content
- Excludes the target note from results
- Returns a ranked list with paths and scores

**All commands use the isolated `--index astro` QMD index.** Without that flag QMD
falls back to the default index, which is rooted entirely in the cyber vault — the
skill would return cyber notes as "related" to an astro note. Never omit it.

## Usage

```
/related-notes 02_Targets/Nebulae/NGC7000-North-America.md
/related-notes 03_Techniques/Capture-Planning-Rules.md
/related-notes [[QuadBand-OSC-Workflow]]
```

## Workflow

### Step 1: Read Target Note

Read the specified note. Extract:
- YAML `title` field
- YAML `type` field (this vault uses `type`, not `document_type`)
- YAML `tags` (first 5)
- Type-specific fields worth querying on, when present:
  - target notes: `designation`, `common_name`, `object_type`, `constellation`
  - capture sessions: `date`, `targets`, `equipment`
  - equipment notes: the device name itself
- First 200 characters of body content

### Step 2: Construct Query

Build a search query from the extracted topic. Combine title keywords + key tags into a natural query string.

Example: note titled "NGC 7000 — North America Nebula" with `object_type: nebula`,
`constellation: Cygnus`, tag `target/nebula` → query:
`"nébuleuse NGC 7000 North America Cygnus grand champ bande étroite"`

### Step 3: Run QMD Search

```bash
qmd --index astro query "<constructed query>" --files -n 12
```

> If `qmd query` errors on the reranker context size, fall back to
> `qmd --index astro search "<constructed query>" --files -n 12` (BM25, no reranking).

### Step 4: Filter and Present

- Remove the target note from results
- Present top 10 as a ranked list:

| # | Score | Collection | Title | Path |
|---|-------|------------|-------|------|
| 1 | 0.91 | sessions | 2026-07-27 Capture | 05_Sessions/2026/Capture/2026-07-27-Capture.md |
| 2 | 0.85 | techniques | Integration-Budget | 03_Techniques/Integration-Budget.md |

### Step 5: Offer Follow-up

Ask if the user wants to read any of the related notes or add wikilinks between them.
