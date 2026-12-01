# Website

Static study page. `npm ci && npm run build` writes dist/ (index.html, 404.html, data.json). `build/project_data.py` builds data.json from the validated extension run only; `npm run check` compares every field back. `tools/check_export.py <note.json>` checks a case note exported from the bench. Set SITE_BASE for a non-root base path. QA: `node ../../toolkit/qa/qa.mjs <package>`.
