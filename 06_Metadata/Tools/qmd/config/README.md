# QMD index configuration — versioned copy

`~/.config/qmd/` lives **outside** the vault and is therefore not backed up by vault
git. This is a copy, kept so the configuration survives a reinstall. Same convention
as the cyber vault's `06_Metadata/Tools/qmd/config/`.

| File | Live location |
|---|---|
| `astro.yml` | `~/.config/qmd/astro.yml` (`qmd --index astro`) |

**The live file is authoritative.** Copy back after a reinstall, then reindex:

```bash
cp 06_Metadata/Tools/qmd/config/astro.yml ~/.config/qmd/astro.yml
qmd --index astro update && qmd --index astro embed
```

And copy forward after any edit to the live file, or this copy silently goes stale:

```bash
cp ~/.config/qmd/astro.yml 06_Metadata/Tools/qmd/config/astro.yml
```

Drift check:

```bash
diff ~/.config/qmd/astro.yml 06_Metadata/Tools/qmd/config/astro.yml
```

Worth running: the cyber vault's copy of `personal.yml` had drifted to roughly a
third of the live file's size before anyone noticed. Nothing warns you.

## Why the `--index astro` flag is not optional

Without it, `qmd` uses the **default** index, which is rooted entirely in the cyber
vault. A search from this vault does not fail — it answers with cyber notes. That is
why `vault-search`, `related-notes` and `recall` all carry the flag in every command,
and why it must stay there.

## Collections

Seven in default scope — `equipment`, `targets`, `techniques`, `processing`,
`sessions`, `reference`, `plans` — plus two that are `includeByDefault: false` and
reachable only with `-c`: `transcripts` (session exports) and `instructions` (the
vault's own CLAUDE.md files).

`instructions` exists because the CLAUDE.md files were beating real content in
default scope. Measured 2026-07-31 on *"règles avant de planifier une nuit"*:

| | Before | After |
|---|---|---|
| 1 | `reference/CLAUDE.md` — 0.88 | `techniques/Dark-Sky-Sites.md` — 0.50 |
| 2 | `sessions/CLAUDE.md` — 0.56 | `techniques/Capture-Planning-Rules.md` — 0.41 |
| 3 | `techniques/Capture-Planning-Rules.md` — 0.43 | `sessions/…/2026-05-25-Capture.md` — 0.39 |

They are ignored in `reference` and `sessions` and held in `instructions` instead —
still findable with `-c instructions`, never arriving unsolicited. Same shape as
`administration` in `personal.yml`, which ignores `Identifiants*.md` because
`credentials` holds them.

The `context:` blurb of each collection is not decorative: QMD feeds it to query
expansion and displays it with every result. It is read **live from the YAML** —
editing a blurb takes effect on the next query, with no `update`/`embed` needed
(verified 2026-07-31; `update` reported "33 unchanged" and `embed` "all content
hashes already have embeddings" after a full blurb rewrite).

Reindexing *is* required when vault documents change, which the collections pick up
on `qmd --index astro update`.

## Automatic refresh (since 2026-12-29)

`../qmd_refresh.sh` runs `update` then `embed` from two hooks in `.claude/settings.json`:

- **SessionStart**: always. Catches notes edited in Obsidian, git pulls and deletions.
- **Stop**: only if a note changed since the last success (session exports excluded).

A failure is printed at session start and logged to `~/.cache/qmd/astro_refresh.log`.
The index is refreshed only through Claude sessions opened in this vault: with none
opened, it ages. Before that date nothing refreshed it, and it had gone 151 days stale.
Not a launchd job, because macOS denies launchd agents access to `~/Documents`.
