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
`sessions`, `reference`, `plans` — plus `transcripts`, which is `includeByDefault:
false` and reachable only with `-c transcripts`.

The `context:` blurb of each collection is not decorative: QMD feeds it to query
expansion and displays it with every result. It is read **live from the YAML** —
editing a blurb takes effect on the next query, with no `update`/`embed` needed
(verified 2026-07-31; `update` reported "33 unchanged" and `embed` "all content
hashes already have embeddings" after a full blurb rewrite).

Reindexing *is* required when vault documents change, which the collections pick up
on `qmd --index astro update`.
