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
- `transcripts` (Claude Code session exports) is out of scope by default — reach it explicitly with `-c transcripts`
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

> This index is small (~210 documents). An unscoped query spreads across seven
> collections and a precise note can fall out of the top 10 while ranking #2 within
> its own collection. When the user's question clearly targets one collection, pass
> `-c` — or re-run scoped if the unscoped top 10 looks off-topic.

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
