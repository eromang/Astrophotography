---
name: recall
description: Load context from vault memory. Topic queries use QMD hybrid search over the astro index. Temporal and graph modes need helper scripts that are not installed in this vault. Every recall ends with "One Thing" - the single highest-leverage next action synthesized from results. Use when user says "recall", "what did we work on", "load context about", "remember when we", "prime context", "session history".
argument-hint: [TOPIC]
allowed-tools: Bash(qmd:*), Bash(python3:*)
---

# Recall Skill

Load context from vault memory. Every recall ends with the **One Thing** — a concrete, highest-leverage next action synthesized from the results.

## Availability in this vault

Verified 2026-07-31. This skill was copied from the cyber vault, which ships helper
scripts this vault does not have.

| Mode | Status | Why |
|---|---|---|
| **Topic** (`/recall gradient extraction`) | **Works** | Pure QMD, no scripts needed |
| Temporal (`/recall yesterday`) | **Unavailable** | Needs `scripts/recall_day.py` — this skill has only `SKILL.md` and `workflows/` |
| Graph (`/recall graph last week`) | **Unavailable** | Needs `scripts/session-graph.py` — absent |
| Daily recall note (Step 6) | **Disabled** | Writes to `01_Projects/Claude-Recalls/` and needs `DAILY_RECALL_TEMPLATE.md`; neither exists here (this vault starts at `01_Equipment/`) |

If asked for a temporal or graph recall, say plainly that the mode is not installed
in this vault rather than inventing a substitute. Session history is still reachable
two ways: the exported transcripts (`qmd --index astro query "…" -c transcripts`)
and the raw Claude Code JSONL under
`~/.claude/projects/-Users-ericromang-Documents-Obsidian-Astrophotography/`.

## What It Does

- **Topic queries**: QMD hybrid search (BM25 + vector + reranking) across the astro collections — `equipment`, `targets`, `techniques`, `processing`, `sessions`, `reference`, `plans`. Two collections are opt-in: `-c transcripts` (session exports) and `-c instructions` (the vault's CLAUDE.md files).
- **One Thing synthesis**: after presenting results, synthesizes the single most impactful next action based on what has momentum, what's blocked, and what's closest to done. Specific, not generic.

**All commands use the isolated `--index astro` QMD index.** Without that flag QMD
falls back to the default index, which is rooted entirely in the cyber vault — a
recall would load cyber context into an astro session. Never omit it.

## Usage

```
/recall stratégie de calibration
/recall où en est le retraitement de NGC 7000
/recall décisions sur le logger de monture -c transcripts
```

## Workflow

See `workflows/recall.md` for routing logic and step-by-step process.
