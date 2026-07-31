# Recall Workflow

Load context from vault memory using QMD search over the isolated astro index.

> **Every QMD command below carries `--index astro`.** Without it QMD uses the
> default index, which is rooted entirely in the cyber vault. The search would not
> fail — it would answer with cyber notes. Never drop the flag.

## Step 1: Classify Query

Parse the user's input after `/recall` and classify:

- **Topic** — mentions a subject: "stratégie de calibration", "retraitement NGC 7000", "logger de monture"
  → Go to Step 2
- **Temporal** — "yesterday", "last week", a date, "what was I doing"
  → **Not installed in this vault.** Say so (see the availability table in `SKILL.md`) and offer the two fallbacks: `-c transcripts` for exported session notes, or reading the raw JSONL under `~/.claude/projects/-Users-ericromang-Documents-Obsidian-Astrophotography/`. Do not improvise a replacement.
- **Graph** — starts with "graph"
  → **Not installed in this vault.** Same handling as temporal.

## Step 2: Topic Recall (QMD Hybrid Search)

Uses `qmd query` (hybrid: BM25 + vector + reranking) for best recall quality.

**Step 2.1: Run hybrid search across the default-scope collections:**

```bash
qmd --index astro query "USER_QUERY" --files -n 10
```

This searches `equipment`, `targets`, `techniques`, `processing`, `sessions`,
`reference` and `plans` with query expansion and reranking. Results include
relevance scores.

**Step 2.2: If the question is about past working decisions rather than vault
knowledge**, also search the opt-in transcripts collection:

```bash
qmd --index astro query "USER_QUERY" -c transcripts --files -n 5
```

**Step 2.3: If results look off-topic**, re-run scoped to the collection the
question actually targets. This index holds only ~210 documents across seven
collections, so an unscoped query can miss a note that ranks near the top within
its own collection:

```bash
qmd --index astro query "USER_QUERY" -c <collection> --files -n 10
```

**Step 2.4: Deduplicate results** by document path. If the same doc appears in
multiple searches, keep the highest score. Present top 10 unique results, grouped
by collection.

> If `qmd query` errors on the reranker context size for a long document, fall back
> to `qmd --index astro search "USER_QUERY" --files -n 10` (BM25, no reranking).

## Step 3: Fetch Full Documents

For the top 3 most relevant results, get the full document:

```bash
qmd --index astro get "qmd://collection/path/to/file.md" -l 50
```

Use the paths returned from Step 2. The `-l 50` flag limits to 50 lines (adjust for
very large files).

## Step 4: Present Structured Summary

Organize results by collection, leading with whichever carries the answer:

**Targets / Sessions** — what was actually imaged, how much integration, under what conditions
**Techniques / Processing** — the rule, workflow or QA gate that applies
**Plans / Transcripts** — why a choice was made, and when

Keep this concise — it's context loading, not a full report.

## Step 5: Synthesize "One Thing"

After presenting recall results, synthesize the single highest-leverage next action.
This replaces a generic "what would you like to work on?" with a concrete
recommendation.

**How to pick the One Thing:**
1. What has momentum — recent sessions, work mid-flow
2. What's blocked — removing a blocker unlocks downstream work
3. What's closest to done — finishing beats starting
4. Weigh urgency: an imaging window that closes seasonally, a target whose
   integration budget is nearly complete, a pending reprocess

**Format:** bold line at the end of results:

> **One Thing: [specific, concrete action]**

**Good examples:**
- **One Thing: Finish the NGC 6960 reprocess — the 2026-07-27 subs are culled and stacked, only the gradient pass is left**
- **One Thing: Refresh `integrations:` on the 2026-07-27 capture note — it still carries planned minutes, so Integration-Budget is understating IC 5070**

**Bad examples (too generic):**
- "Continue the processing work"
- "Pick up where you left off"

If the results don't carry enough signal for a clear One Thing, skip it and ask
"What would you like to work on from here?" instead.

## Fallback: No Results Found

```
No results found for "QUERY". Try:
- Different search terms
- A specific collection: -c equipment | targets | techniques | processing | sessions | reference | plans
- The opt-in collections: -c transcripts (session exports), -c instructions (vault CLAUDE.md)
```

## Notes

- Topic queries use hybrid search (`qmd --index astro query`) — expansion + reranking
- Fall back to BM25 (`qmd --index astro search`) only if `qmd query` fails or times out
- If a result is truncated or you need more context, fetch with `-l 100` or higher
- Temporal, graph and daily-recall-note modes are not installed in this vault — see the availability table in `SKILL.md`. Do not create `01_Projects/` here; this vault starts at `01_Equipment/`.
