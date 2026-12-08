# Trsee — agent instructions

## Custom skills on this machine (required)

Team skills live under **`/home/ubuntu/.cursor/skills/<skill-name>/SKILL.md`**.

On every task: if a skill matches, **read `SKILL.md` in full** and follow it before improvising.

Staging copy: `/home/ubuntu/.cursor/skills-staging/cursor-skills/`

Cursor built-ins when relevant: `/home/ubuntu/.cursor/skills-cursor/` (canvas, walkthrough-artifacts, env-setup, …).

---

## Trsee default skills (owner-configured)

These six skills are **in scope by default** for Trsee work. Read and apply them whenever the task touches that area (not only when the user names the skill).

| Skill | When to use on Trsee |
|--------|----------------------|
| **`audit-content-for-ai-tells`** | Any user-facing copy in the app, README, PR descriptions, docs, or chat strings — review and de-AI before shipping. |
| **`aze-writing`** | All Azerbaijani (`az`) UI strings, marketing copy, and EN→AZ for the orchard / ag context. |
| **`dashboard-design`** | **Before** implementing or redesigning dashboard or map UI: requirements → layout → visualization plan. |
| **`dashboard-design-evaluator`** | **After** meaningful dashboard/UI changes: evaluate screenshots and produce the HTML eval report (e.g. under `docs/`). |
| **`em-business-case-reviewer`** | Trsee product narrative, ROI, pilot economics, investment / rollout slides or memos — pressure-test assumptions and decision readiness. |
| **`mds-design-system`** | UI structure, spacing grid, elevation, typography hierarchy, forms, tables, dataviz layout — see **Trsee branding override** below. |

### Trsee branding override (`mds-design-system`)

Use the **MDS skill for discipline** (4px spacing, consistent elevation, accessible contrast, component layout patterns, token-minded CSS).

Do **not** apply McKinsey visual identity on Trsee:

- **No** McKinsey fonts (Bower, McKinsey Sans), **no** Firm blue/cyan palette, **no** McKinsey logos or “looks like McKinsey” styling.
- **Use Trsee tokens** already in prototypes: orchard green `#1F5D3A`, persimmon accent `#E36F1E`, ink `#14201A`, chalk backgrounds, **Inter / Inter Tight** (and IBM Plex Mono for tree IDs).
- Treat MDS as a **layout and quality bar**, with **Trsee** as the brand layer on top.

### Typical workflow (dashboard work)

1. `dashboard-design` — plan  
2. Implement in `prototypes/` with `mds-design-system` (Trsee tokens only)  
3. `audit-content-for-ai-tells` + `aze-writing` for copy  
4. `dashboard-design-evaluator` — screenshot → HTML report  
5. `em-business-case-reviewer` when the deliverable is a business case, not pure UI  

---

## Other skills (use when the task matches)

| Skill | Trigger (use when…) |
|--------|---------------------|
| `html-security` | Before sharing self-contained HTML externally |
| `archive-before-editing` | Before overwriting versioned deliverables |
| `factcheck` | Fact-check docs; export gate |
| `financial-modeling` / `xlsx` / `excel-house-style` | Spreadsheets and models |
| `docx` / `pdf` / `pptx` / deck skills | Office deliverables |
| `snappy-upload` | Share HTML via Snappy |
| … | Full list: `ls ~/.cursor/skills/` |

### If a skill is missing on disk

Note it in the reply and use the **env-setup** skill — do not skip configured workflows silently.