# Handoff — 2026-11-30

## Current repository state

- Local branch: `main`
- `HEAD`: `cb7bab3 Merge platform admin access fixes into develop`
- `origin/main`: `cb7bab3`
- `origin/develop`: `cb7bab3`
- `origin/fix/platform-admin-access`: `a899ac0`
- `origin/deployment/render-ready`: `0c68206`
- No commits, PRs, or pushes were made after the final DOCX cleanup.
- Microsoft Word was closed before the final DOCX saves. Clear any `~$*` lock files before editing those DOCX files again.

## Local-only files in the worktree

These must stay out of commits unless the user explicitly says otherwise:

- `docs/AssetTrack-Bucog-KenEdrian-G1-PD2-filled.docx`
- `docs/AssetTrack-Bucog-KenEdrian-G1-PD3-updated.docx`
- `docs/Bucog-KenEdrian-SDD.docx`
- `image.png`
- `instrctors requirements.md`
- deleted `docs/Bucog-Ken-Edrian-SDD.pdf`
- `HANDOFF.md`
- any Word `~$*` lock files

`docs/Bucog-Ken-Edrian-SDD.pdf` remains deleted locally. Do not regenerate any PDF version of the DOCX files.

## Done earlier in this session

- Deployment/hardening work was committed and pushed earlier:
  - `c292895`
  - `cba6797`
  - `518b71f`
  - `1a99267`
  - `0c68206`
- Platform-admin isolation was committed and pushed:
  - `a899ac0 Keep platform administrators in the admin console`
  - merged into `develop` and `main` as `cb7bab3`
- Superusers:
  - cannot log in at `/accounts/login/`
  - must use `/admin/login/`
  - are redirected away from `/accounts/dashboard/` to `/admin/`
  - get 403 on tenant dashboards/views
- Full suite was verified earlier at **152 tests OK**.
- `check`, `makemigrations --check --dry-run`, and `git diff --check` were clean after the code changes.

## Done in the final DOCX pass

### `docs/Bucog-KenEdrian-SDD.docx`

Restored locally from git history blob `8ea7d9e:docs/Bucog-KenEdrian-SDD.docx`, then updated to match the app:

- Version `1.1`, date `11/30/2026`
- Added revision-history entry
- Added Platform Administrator / Developer as a primary user
- Documented `/admin/login/` only for superusers
- Added F-10 Company Registration and Platform Control
- Added business rules BR-22–BR-28
- Removed obsolete `department` entity and data dictionary table
- Added `company_registration_request`
- Added `return_requested` and `return_requested_at`
- Added company `is_active`
- Updated active-checkout rule to `one_active_checkout_per_device`
- Changed checklist from PDF to DOCX
- Removed local branch wording from key-files text

Final cleanup in this session:

- `Table: company_registration_request` was found sitting under the wrong heading. Its 8×4 Word table was moved directly under its own heading.
- `Table: system_settings` now has its own 9×4 Word table directly under its heading.
- All 9 data dictionary headings are immediately followed by their own proper Word tables with visible borders, shaded bold headers, and repeat-header rows.
- Both ERD images were redrawn and simplified:
  - entity boxes only
  - relationship lines with cardinality markers/labels
  - no relationship summary tables
  - no legend, notes, platform-admin callout, or other clutter
  - `company_registration_request` is included in the accounts ERD
- Cover image unchanged.
- No PDF was created.

### `docs/AssetTrack-Bucog-KenEdrian-G1-PD3-updated.docx`

Updated locally to match the final repository state:

- Final verification references `cb7bab3`
- Mentions migrations `assets/0016` and `accounts/0012`
- Platform-admin access-control evidence added
- Platform Admin / Developer test-account row added
- Dates set to `11/30/2026`

Final cleanup in this session:

- “Branches and Pull Requests” now has only real PR-linked rows:
  - `hardening/validation-and-error-handling` → PR [#31](https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/31)
  - `hardening/security-and-access-control` → PR [#34](https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/34)
  - `main` → `develop` → PR [#35](https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/35)
- All `No PR`, local-branch, and no-PR wording rows were removed.
- Local branch names were removed from related narrative text.
- PR links are clickable hyperlinks.
- The 4 embedded screenshots are unchanged.
- Filled fields remain **Calibri 9.5**, non-bold and non-italic.

## Verification already done

- Both DOCX files reopen successfully.
- 9/9 SDD data dictionary headings are immediately followed by their own tables.
- 3/3 PD3 branch rows have GitHub PR links.
- No `No PR`, `fix/platform-admin-access`, or local F-10 branch wording remains in PD3.
- SDD cover image unchanged.
- PD3 screenshots unchanged.
- Only existing PDFs remain:
  - `docs/AssetTrack-Bucog-KenEdrian-G1-PD2.pdf`
  - `docs/AssetTrack-Bucog-KenEdrian-G1-PD3.pdf`
- No PDF was generated or modified.
- No commit or push was made after the final DOCX edits.

## Useful temp artifacts

These are outside the repo and are not part of any commit:

- `C:\Users\ken\AppData\Local\Temp\opencode\make_erds_v3.py`
- `C:\Users\ken\AppData\Local\Temp\opencode\erd_core_v3.png`
- `C:\Users\ken\AppData\Local\Temp\opencode\erd_accounts_v3.png`
- `C:\Users\ken\AppData\Local\Temp\opencode\fix_erd_and_dict.py`
- `C:\Users\ken\AppData\Local\Temp\opencode\verify_sdd_v3.py`
- `C:\Users\ken\AppData\Local\Temp\opencode\final_doc_fixes.py`
- `C:\Users\ken\AppData\Local\Temp\opencode\verify_final_docs.py`

## Next steps

1. Visually review both simplified ERD images in Word. The files were verified programmatically, but images cannot be visually previewed in this environment.
2. If the user wants the DOCX files committed, ask explicitly first. Use a plain human commit message and stage only the intended files.
3. Keep all local-only files listed above out of commits.
4. Never commit `.env` or any real secrets.
5. Do not generate or regenerate PDF versions.
6. Before any deployment:
   - run `python manage.py migrate` locally if not already done
   - rerun `python manage.py test`, `python manage.py check --deploy`, and `makemigrations --check --dry-run`
   - configure Render using `deployment steps.md` and `.env.example` only
7. Do not push to GitHub unless the user explicitly asks in a new request.
