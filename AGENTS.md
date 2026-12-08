# Trsee — agent instructions

## Custom skills on this machine (required)

This Cloud Agent environment installs **32 team skills** under:

**`/home/ubuntu/.cursor/skills/<skill-name>/SKILL.md`**

On **every task**, before improvising:

1. Decide whether any skill below matches the user request (including implicit matches — e.g. dashboard screenshot → evaluator).
2. If yes, **read that `SKILL.md` in full** and follow its workflow exactly.
3. Prefer skills over generic advice for deliverables they cover (decks, Excel, fact-check, AZE copy, dashboard eval, etc.).

Staging copy (same content): `/home/ubuntu/.cursor/skills-staging/cursor-skills/`

Also use Cursor built-ins when relevant: `/home/ubuntu/.cursor/skills-cursor/` (agent-sdk, canvas, env-setup, walkthrough-artifacts, …).

### Skill routing table

| Skill | Trigger (use when…) |
|--------|---------------------|
| `dashboard-design` | Planning or designing a dashboard (requirements → layout → viz) before coding |
| `dashboard-design-evaluator` | Reviewing/evaluating dashboard or analytics UI screenshots; scored HTML report |
| `mds-design-system` | McKinsey MDS fonts, colors, tokens in UI code |
| `html-security` | Before sharing self-contained HTML externally; secrets/PII/XSS scan |
| `archive-before-editing` | Before overwriting versioned deliverables (.pptx, .xlsx, .html, etc.) |
| `audit-content-for-ai-tells` | Humanizing AI-drafted prose |
| `aze-writing` | Azerbaijani copy for KTN / Ministry of Agriculture |
| `factcheck` | Fact-check docs against KB/web; PASS/WARN/BLOCK gate |
| `financial-modeling` | Excel financial models, DCF, WACC, McKinsey model standards |
| `excel-house-style` | Formatting Excel to house style |
| `xlsx` | Any spreadsheet as primary input/output |
| `docx` | Word documents |
| `pdf` | PDF read/create/manipulate |
| `pptx` | Generic PowerPoint read/edit |
| `pptx-mck-page-creator` | Build McKinsey-style decks from template bank |
| `mckinsey-deck-crafter` | CREATE or REVIEW McKinsey decks / storylines |
| `mckinsey-em-deck-review` | EM-level deck review |
| `mckinsey-lede` | Slide action titles / ledes |
| `mckinsey-writing` | McKinsey prose structure and style |
| `mckinsey-problem-solving` | Issue trees, MECE, synthesis |
| `em-business-case-reviewer` | Business case / investment case QA |
| `sg-interactive-deck-maker` | PPTX → interactive HTML presentation |
| `snappy-upload` | Share self-contained HTML/Markdown via Snappy |
| `ktn-weekly-deck` | KTN weekly DnA discussion HTML deck |
| `thinkcell-v2` | Think-cell charts (read skill for triggers) |
| `agentic-icons-lite` | Icons on slides without Python |
| `markitdown-convert` | Document conversion (read skill) |
| `second-brain` | Personal knowledge workflow (read skill) |
| `build-voice-skill` | Build email voice skill from Outlook |
| `miralam-email-voice` | Draft email as Miralam |
| `outlook-triage` | Outlook inbox/calendar triage (Windows COM) |
| `onenote-com` | OneNote read/write (Windows COM) |

### Trsee prototype work (default skills)

| Task | Skills |
|------|--------|
| Web/phone dashboard UI changes | `dashboard-design` → implement; `dashboard-design-evaluator` after meaningful UI changes |
| HTML prototypes in `prototypes/` | `html-security` if sharing outside the team |
| Overwriting eval reports in `docs/` | `archive-before-editing` |
| Azerbaijani UI copy | `aze-writing` |

### If a skill is missing on disk

The zip is expected at environment install from `cursor-skills.zip`. If `~/.cursor/skills/` is empty, note it in the reply and use env-setup skill to fix the environment — do not silently skip skill workflows.