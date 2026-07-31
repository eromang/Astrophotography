---
name: vault-search
description: Semantic search across the entire vault using QMD. Use when user says "search vault", "find notes about", "what do I have on", "vault search".
user-invocable: true
argument-hint: <query> [-c collection]
allowed-tools: Bash(qmd:*), Bash(PATH=*qmd:*), Read
---

# Vault Search Skill

Semantic search across all astro vault collections using QMD hybrid search (BM25 + vector + reranking).

## What It Does

- Searches the astro collections by default: `equipment`, `targets`, `techniques`, `processing`, `sessions`, `reference`, `plans`
- **All commands use the isolated `--index astro` QMD index.** Without that flag QMD falls back to the default index, which is rooted entirely in the cyber vault — the search would answer with cyber notes instead of failing. Never omit it.
- Two collections are out of default scope and reachable only with `-c`: `transcripts` (Claude Code session exports) and `instructions` (the vault's own CLAUDE.md files)
- Optional collection filter with `-c <collection>`
- Returns ranked results with relevance scores
- Offers to read top results

## Usage

```
/vault-search règles avant de planifier une nuit
/vault-search intégration cumulée NGC 7000 -c targets
/vault-search contrôle de gradient après empilement -c processing
/vault-search horizon du balcon azimut -c techniques
/vault-search pourquoi on a changé le workflow quadband -c plans
```

## Workflow

See below for step-by-step process.

### Step 1: Parse Input

Extract:
- **query**: everything before `-c` flag (or entire input if no flag)
- **collection**: value after `-c` (optional, defaults to all default-scope collections)

### Step 2: Run QMD Search

```bash
qmd --index astro query "<query>" --files -n 10
```

Or with collection filter:
```bash
qmd --index astro query "<query>" -c <collection> --files -n 10
```

> If `qmd query` errors on the reranker context size for a long document, fall back to
> `qmd --index astro search "<query>" --files -n 10` (BM25, no reranking).

### When to scope with `-c`

This index holds ~210 documents across seven default collections. That is small
enough that an unscoped query spreads thin: **a query can miss a document it names
outright.** Measured 2026-07-31 — `filtre quadband Antlia` ranks
`01_Equipment/Filters/Antlia-FQuad.md` **#2 with `-c equipment`** and **outside the
top 10 without a scope**. Scoping is not a refinement here, it is often the condition
of the recall.

Pass `-c` whenever the question clearly belongs to one collection:

| The question is about… | Scope |
|---|---|
| a piece of gear, a filter, a camera, the mount — also ASIAIR, Stellarium, GraXpert (filed under Accessories) | `-c equipment` |
| a sky object: visibility, framing, accumulated integration, which nights it was shot | `-c targets` |
| how many hours on a target, campaign history, does it fit the FOV, balcony horizon, planning rules, mount diagnostics, sampling/SNR theory | `-c techniques` |
| PixInsight workflows, per-module references, QA gates, calibration masters | `-c processing` |
| what happened on a given night, weather, accepted subs, a processing run, a campaign | `-c sessions` |
| the imported third-party tutorials or the README | `-c reference` |
| why a workflow was designed the way it is (specs and plans, March 2026) | `-c plans` |
| a past working decision — when and why something was done | `-c transcripts` (opt-in) |
| the vault's own conventions: tag taxonomy, naming, frontmatter contracts | `-c instructions` (opt-in) |

If the unscoped top 10 comes back off-topic, do not report "nothing found" — re-run
with the scope the question points to.

### Step 3: Format Results

Present results as a table:

| # | Score | Collection | Title | Path |
|---|-------|------------|-------|------|
| 1 | 0.93 | techniques | Capture-Planning-Rules | 03_Techniques/Capture-Planning-Rules.md |
| 2 | 0.87 | targets | NGC 7000 — North America | 02_Targets/Nebulae/NGC7000-North-America.md |

### Step 4: Offer Follow-up

Ask if the user wants to:
- Read any of the top results
- Refine the search
- Search a specific collection
