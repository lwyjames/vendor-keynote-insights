# Project register contract

Use UTF-8 JSON. Resolve local paths relative to the register file. Never embed credentials. Empty template arrays are preparation placeholders, not completed work.

Keep this register internal by default. Store evidence locators, supporting observations, fact/demo/plan/inference distinctions, uncertainty, source conflicts and capture status here, keyed by stable slide IDs. The user-facing Manifest remains the single content authority and defaults to core expression, page content, visual intent and optional speaker notes. Expose the internal records only on explicit request; material product qualifiers remain in page content.

- `revision`: approved content/assets revision; change when either changes.
- `manifest`: canonical manifest path. Synchronize slide identity/order/title from it; never edit content only in this register.
- `sources`: objects `{id, kind, url, designated_by_user}`. Kind: `video`, `official`, `transcript`. URL can be a local path for supplied transcript. Only mark designation true with session evidence.
- `claims`: `{id, type, text, evidence:[{source_id, locator}], uncertainty}`. Type: `fact`, `demo`, `plan`, `inference`. Locator is timestamp, section or page. Inferences also require evidence.
- `glossary`: `{official_name, description, first_slide_id}`. Validate exact naming and first-use explanation manually against rendered text; the validator cannot infer semantics.
- `slides`: ordered `{id, title, claim_ids, asset_ids, parallel_groups}`; `parallel_groups` is optional list of lists of asset IDs, e.g. `[["a1","a2","a3"]]`. Use it only for parallel visual cards; all-text layouts require no image group. No second copy of slide body here.
- `assets`: `{id, source_id, locator, supports_claim, slide_ids, status, path, crop, subject_box}`. Status: `planned` or `saved`. Path required for saved files. Crop/subject_box are `[left, top, right, bottom]` in normalized original-image coordinates 0..1. Subject box bounds the protected content, not the whole scene. The crop must contain it. Multiple essential subjects: use their enclosing box. Whole-image use: crop `[0,0,1,1]`. These assertions require source and final-crop visual inspection.
- `requested_formats`: subset of `html`, `pdf`, `pptx`, `zip`. Track Site in `site`, not as a hashed local file.
- `artifacts`: generated with record_artifact.py. Each record stores format, path, sha256, revision, slides (ordered id and title), manifest_sha256, inspection and visual_review. Recording resets visual_review to pending. Only after actual review of this file may the reviewer mark it passed. Inspect the offline directory package as a ZIP as well as the entry HTML when applicable.
- `site`: null, or an explicitly authorized deployment record containing url, revision, manifest_sha256 and verified. Set verified only after checking the actual deployment. Do not store credentials.
- `approval_pin`: written by approved_pages.py sync --apply. It records schema, project_id, revision, manifest_sha256 and inventory_sha256. Do not edit these values manually. A new project starts without a pin.

Run `validate_project.py register.json` while working; errors exit 1, clean checks exit 0, unreadable/invalid input exits 2. Add `--delivery` to require an existing manifest, nonempty slides, saved assets, requested outputs, matching hashes/revisions/ordered slides and actual visual review records. Source omissions are warnings during preparation; any source used by a claim/asset must still be designated and registered. Delivery requires at least one designated source, but does not demand video when no video evidence was requested. Check source completeness against the brief separately.

These tools verify declared metadata, local files and protected-box containment. They cannot verify the truth of claims, detect actual logos/subtitles, extract slide structure from every format, or certify visual quality. Use actual extraction/render tools and record their observations. Never mark a check passed just to satisfy the validator.

## Adopt the whole-deck approval once

The approved Manifest owns title, identity and order. The register owns evidence and delivery observations. Derive the page inventory at approval and after each change. Use the existing governance validator as CHECK. Do not make the user type IDs or maintain another editable list.

~~~sh
python3 -B "$CHECK" "$MASTER" --require-approved --page-map "$MAP"
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP"
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP" --apply
python3 -B scripts/approved_pages.py compare "$MASTER" "$MAP" "$FILE"
~~~

- Run from the insights directory with absolute paths. The register's manifest path resolves from its own directory. The read-only page map is disposable. Use only fresh successful output from a full approval, never a partial map. The first sync is a dry run. Apply only to the authorized current register. A sync preserves evidence by ID, orders the active pages, updates headings and records a source fingerprint. Migrate evidence before retiring IDs. A changed source resets prior reviews and site verification. Re-evaluate the affected evidence and re-observe current files before carrying any result forward. Never replace the approved source with observations.
- Compare can check an archived file without writing its register. Treat pre-binding records as historical, not failed work. For new deliveries run record_artifact.py with the independently observed page inventory. It pins the exact approved source and file and leaves review pending. After reviewing the actual output, mark only its own version reviewed. A verified site needs its observed version, manifest_sha256 and the verified flag. Do not publish merely to verify a local package.
- Read static HTML slides with data-storyboard-id and a visible h1, h2 or data-slide-title element (lxml). A split cover can include a separate cover-title line. For ZIP inspect the unique index.html offline. For PPTX use native title text and the exact notes marker (python-pptx). For PDF compare ordered page-start title candidates (PyMuPDF), then visually verify layout and page identity from source evidence. Whitespace and Unicode width are normalized only during rendered-title checks. No hidden PDF IDs are inferred. These checks cannot establish audience visibility or visual quality.
- Missing parsers, unrecognized layouts, image-only titles and ambiguous JS presentations remain unresolved. Inspect actual renders, provide a supported independent inventory when available, and report any remaining automated limitation. Do not copy the expected list as evidence or claim a failed check passed. Preserve earlier independent files. Do not block research, proposals or unapproved drafts on final-delivery rules.
