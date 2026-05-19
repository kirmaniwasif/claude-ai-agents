# Skill: Analyze App

This skill covers the analysis phase: reading config, scanning source code, and inspecting the live UI.

## Step 1 — Read config.md

Read `config.md` and extract:
- `app_url` — the base URL (strip trailing slash)
- `source_dir` — absolute or relative path to source code
- `tests_dir` — output directory for tests (default: `./generated_tests`)
- `reports_dir` — output directory for reports (default: `./reports`)

Values appear after their `##` heading on the next non-blank line.

## Step 2 — Scan source code

Use `find` or glob to list files in `source_dir`. Focus on:
- **React/Next.js**: `*.tsx`, `*.jsx`, `*.ts`, `*.js` in `pages/`, `app/`, `components/`, `src/`
- **Vue**: `*.vue` files
- **Angular**: `*.component.ts`, `*.component.html`
- **Plain HTML**: `*.html`, `*.htm`
- **Django/Flask/FastAPI**: `*.html` templates, `views.py`, `routes.py`
- **Config/routing**: `router.js`, `routes.ts`, `urls.py`, `next.config.*`

Skip: `node_modules/`, `.git/`, `dist/`, `build/`, `__pycache__/`, `.next/`, `venv/`, `coverage/`

Read key files to understand:
- **Route definitions** — what pages/URLs exist
- **Component structure** — what UI elements are present
- **Form definitions** — fields, validation, submit handlers
- **Authentication** — login/logout flows
- **Navigation** — menu structure

## Step 3 — Inspect live UI pages

For each discovered page/route:

```bash
python tools/inspect_page.py --url <url> --screenshot <name>.png
```

Output is JSON with: `title`, `headings`, `forms`, `buttons`, `nav_links`, `all_hrefs`, `screenshot`

**Discover additional pages** from `all_hrefs` — filter for hrefs that start with `app_url` or start with `/`. Inspect up to 10 pages total.

## What to note from analysis

- All routes/URLs that exist
- Forms: what fields, validation rules, submit endpoints
- Authentication: is there login? what are the credentials fields?
- Navigation structure: what links connect which pages
- Interactive elements: buttons, dropdowns, modals
- Error states: 404, validation errors, empty states
