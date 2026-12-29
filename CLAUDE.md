# CLAUDE.md — AstroVault

Astrophotography knowledge base managed with Obsidian and Claude Code.

**Version:** 1.0.0

---

## Document Types

| Type | Location | Template |
|------|----------|----------|
| `equipment` | `01_Equipment/{category}/` | `EQUIPMENT_TEMPLATE.md` |
| `target` | `02_Targets/{object_type}/` | `TARGET_TEMPLATE.md` |
| `technique` | `03_Techniques/` | — |
| `processing-workflow` | `04_Processing/{software}/` | — |
| `calibration` | `04_Processing/Calibration/` | — |
| `capture-session` | `05_Sessions/{year}/Capture/` | `CAPTURE_SESSION_TEMPLATE.md` |
| `processing-session` | `05_Sessions/{year}/Processing/` | `PROCESSING_SESSION_TEMPLATE.md` |
| Campaign (multi-session aggregate) | `05_Sessions/{year}/Campaigns/` | — |
| Finder chart PNG | `05_Sessions/{year}/Finder-Charts/` | — |

Templates are in `06_Metadata/Templates/`.

---

## Tag Taxonomy

```
equipment/imaging, equipment/guiding, equipment/optics, equipment/filter, equipment/mount, equipment/accessory
target/nebula, target/cluster, target/galaxy
session/capture, session/processing
processing/pixinsight, processing/siril, processing/calibration
technique/
```

Tags are lowercase, slash-separated. No `#` prefix in YAML. Only use tags from this taxonomy.

---

## Naming Conventions

| Type | Pattern | Example |
|------|---------|---------|
| Equipment | Device name | `ASI2600MCPro.md`, `iOptron-CEM26.md` |
| Target | `{Designation}-{Name}` | `M42-Orion.md`, `NGC7000-North-America.md` |
| Session | `{YYYY-MM-DD}-{Type}` | `2025-03-17-Capture.md` |
| Workflow | `{Type}-Workflow` | `RGB-Workflow.md` |
| Template | `UPPER_SNAKE_CASE` | `CAPTURE_SESSION_TEMPLATE.md` |

---

## YAML Frontmatter

All notes must have YAML frontmatter with at minimum: `title`, `type`, `tags`.

- Dates: `YYYY-MM-DD`
- Wikilinks in YAML: must be quoted — `"[[ASI2600MCPro]]"`
- Tags: no `#` prefix — `- equipment/imaging`
- Lists: use `-` (not `*` or `+`)

`capture-session` notes carry two additional required blocks — `integrations:` (source of truth for [[Integration-Budget]] and [[Campaign-Timeline]]) and `planned_start:` / `planned_end:` (read by the MacBot mount-log scheduler). Their full contracts are in `05_Sessions/CLAUDE.md`, loaded automatically whenever you work with a file under `05_Sessions/`, and also on `06_Metadata/Templates/CAPTURE_SESSION_TEMPLATE.md` through the rule symlink `.claude/rules/session-contracts.md` (verified 2026-10-18 with headless runs). **Read it before writing or editing any session note.**

---

## Language

Content is mixed English and French. Preserve original language of existing content. New content defaults to English.

---

## Equipment Context

Active imaging setup:
- **Camera:** ZWO ASI2600MC Pro (Gain 100, -10°C year-round)
- **Telescope:** William Optics RedCat 51 (250mm f/4.9)
- **Mount:** iOptron CEM26
- **Guide camera:** ZWO ASI385MC
- **Guide scope:** William Optics UniGuide 32mm
- **Autofocuser:** ZWO EAF
- **Filters:** Antlia Quad Band, Optolong L-Pro
- **Controller:** ASIAIR

Location: Tuntange, Luxembourg (Bortle 4), south-facing balcony covering azimuth 120°–302° (ESE through S to WNW, ~180° sweep) with a verified horizon profile (see [[Dark-Sky-Sites]]).

---

## Session Context

At the start of a new session, read `06_Metadata/Agents/Claude/Session-Context.md` for a quick overview of the vault state, active work, key files, and processing lessons.

---

## Claude Code Configuration

- Config: `06_Metadata/Agents/Claude/claude_config.json`
- Skills: `06_Metadata/Agents/Claude/skills/`
- Commands: `06_Metadata/Agents/Claude/commands/`
- Session logs: `06_Metadata/Agents/Claude/Claude-Sessions/` (gitignored)

### Local Python utilities

Not slash commands — invoked directly from the shell. Run from repo root.

| Script | Purpose |
|--------|---------|
| `python3 scripts/fov_atlas.py` | Regenerate the RedCat 51 FOV all-sky atlas PNG |
| `python3 scripts/cull.py <folder>` | Directory light-frame quality culler (SubFrameSelector-equivalent); ranks + auto-rejects outliers, `--apply` moves rejects. Used by `/process-object`. See [[Frame-Culling]]. |
| `python3 scripts/graxpert.py <master>` | Headless GraXpert background extraction + `gradient_check` QA gate (`imprint_corr`); `--sweep` picks the best smoothing. See [[GraXpert-Auto]]. |
| `python3 scripts/mount.py {status\|health\|firmware\|unpark\|timesync\|log}` | CEM26 diagnostics + safe config — local MacBook tool only. No slews (`goto`/`park` were removed), but **`unpark` is not read-only**: it clears the park flag and starts sidereal tracking; `timesync` writes mount config. **Don't run while ASIAIR is connected via TCP** (broadcast bridge — see [[Capture-Planning-Rules#Single-client invariant — mount.py vs ASIAIR]]). |

### Available Skills

Vault skills live in `06_Metadata/Agents/Claude/skills/` and load at project scope through `.claude/skills/` — a real directory holding **one symlink per skill**, unlike `.claude/commands`, which is a single symlink to its whole directory. Verified 2026-07-31, re-verified 2026-10-18: `obsidian-markdown`, `recall`, `related-notes`, `sync-claude-sessions` and `vault-search` all resolve and appear in the session's skill list. If one stops appearing, check its symlink first — the skills are not declared anywhere else. Adding a skill means adding both the directory and its symlink.

> [!warning] QMD searches must carry `--index astro`
> This vault has its own QMD index. Without the flag, `qmd` uses the default index, which is rooted entirely in another vault — a search does not fail, it answers with that vault's notes. `vault-search`, `related-notes` and `recall` all carry the flag in every command; keep it there.
>
> Config: `~/.config/qmd/astro.yml`, versioned copy in `06_Metadata/Tools/qmd/config/`. Seven collections in default scope (`equipment`, `targets`, `techniques`, `processing`, `sessions`, `reference`, `plans`); `transcripts` and `instructions` are opt-in via `-c`. With ~210 documents, an unscoped query can miss a note it names — pass `-c` when the target collection is obvious.
>
> Refresh is automatic: `06_Metadata/Tools/qmd/qmd_refresh.sh`, run by the SessionStart and Stop hooks in `.claude/settings.json`. After editing `astro.yml`, run it by hand with `start`.

### Data Views & Atlases

Canonical routing for analytics questions — don't rebuild; update the underlying frontmatter and the view refreshes.

| Question | Note |
|---|---|
| *"How many hours do I have on target X?"* / *"which targets need more integration?"* | [[Integration-Budget]] (Dataview live from `integrations:`) |
| *"When did I image X?"* / *"what's the campaign history?"* | [[Campaign-Timeline]] (Mermaid Gantt + Dataview chronological log) |
| *"Does X fit the RedCat 51 FOV?"* / *"is X reachable from the balcony?"* | [[FOV-Atlas]] (matplotlib all-sky + Stellarium Oculars workflow) |
| *"What can I image this month?"* | [[Seasonal-Calendar]] |
| *"Where's the processing documentation?"* / *"which workflow, reference, calibration or QA doc do I use?"* | [[00_Processing-Index]] — master index for `04_Processing` (PixInsight tiered MOC → [[00_Index]], calibration library, reprocessing plan); Dataview live |
| *"What are the rules for planning a session?"* | [[Capture-Planning-Rules]] — operational rules paid for in real mistakes; weather gate, multi-night strategy, balcony horizon caveats at az 130-150°, mount.py vs ASIAIR single-client invariant, mount safety. **Read this before drafting any session plan or using `scripts/mount.py`.** |

---

## Rules

1. Follow templates exactly when creating new notes
2. Only use tags from the taxonomy above
3. Use `[[wikilinks]]` for internal references, `[text](url)` for external
4. Place notes in the correct folder per the routing table
5. Do not commit files in `.gitignore`. As of 2026-10-18 it ignores: `06_Metadata/Agents/Claude/Claude-Sessions/`, `06_Metadata/Agents/Claude/state/`, `.claude/settings.local.json`, `.obsidian/`, `Markwhen/`, `*-mount-log.json` (mount.py telemetry), `__pycache__/` and `*.pyc`, `.DS_Store`. **`scripts/` is versioned** (every `.py`, its tests, `conftest.py`, `install-git-hooks.sh`); only its `__pycache__/` is ignored. `.claude/settings.json` is versioned too. Four patterns match nothing today (`06_Metadata/Agents/Claude/settings.json`, `…/settings.local.json`, `…/skills/recall/scripts/`, `…/skills/sync-claude-sessions/scripts/`): none of those paths exist. `.gitignore` itself is the source of truth: re-check it with `git status --ignored` before relying on this list.
