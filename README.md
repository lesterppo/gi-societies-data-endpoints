# gi-societies-data-endpoints

Public reverse-API access to major gastroenterology & hepatology societies,
mapped with [Reverse API Engineer](https://github.com/kalil0321/reverse-api-engineer)
(Firefox HAR capture → engineer) plus direct API probing. Live-verified 2026-12-25.
No accounts, keys or personal data; public metadata/links only, paywalls respected.

| Society | Verdict | Route |
|---|---|---|
| AGA | GREEN | WordPress REST: `clinical-guidance` CPT (205), posts, search, feed, events |
| ACG | YELLOW-GREEN | wp search + RSS feed only (posts/pages 401); guidelines = HTML PDF index |
| AASLD | GREEN | Drupal JSON:API: article/event/practice-guidelines/HCV nodes, title filter |
| EASL | GREEN | WordPress REST posts/search/pages; CPG page → 11 `/publication/cpg-*` |
| ASGE | GREEN | Sitefinity OData: practiceguidelines (131), news, events, GIE articles (19k) |
| ESGE | GREEN/YELLOW | Angular page-JSON `api/live/pages/{guidelines,publications,events}` |
| UEG / BSG / APASL / WGO | YELLOW | SSR/static HTML indexes (BSG sitemap, WGO guideline list) |
| Journals | GREEN | RSS: Gastroenterology, CGH, J Hepatol, Gut, UEG J. Crossref ISSN: Hepatology, Endoscopy, AJG (publisher feeds blocked) |

## CLI (stdlib only)

```bash
python3 gi_societies.py societies
python3 gi_societies.py guidelines --society aga,aasld,asge,easl,esge -n 5
python3 gi_societies.py news -n 5
python3 gi_societies.py events --society aga,aasld,asge,acg
python3 gi_societies.py search "H. pylori"
python3 gi_societies.py journals gastroenterology -n 5
python3 gi_societies.py guidelines --json
```

Traps (ACG 401s, ASGE `$select`, AASLD sort/test nodes, ESGE shell) are in
`endpoints.json`. Unofficial endpoints: fail soft, cache, respect rate limits
and each society's terms. Guideline titles/links only — always read the full
guideline before clinical use.

Batch 2 (2026-12-25): NASPGHAN/HKSGE/JSGE WordPress REST GREEN;
JGES feed+guideline-DOI page (REST 401); ECCO/JSH/KSG/KASL/CSGE/HKASLD
YELLOW HTML/SPA/Wix. Journals via Crossref add JCC, JPGN, DEN,
Hepatology Research, Clinical Endoscopy, Gut and Liver, Clin Mol Hepatol.

Batch 3 (2026-12-25): INASL/THASL/APSDE WordPress REST GREEN
(INASL clinical_guidelines CPT); ESPGHAN/GESA/WEO/CAG/AHA/ISG YELLOW
HTML/sitemap; AOCC/GSS/GAT/ANZGITA/HKIBD unresolved, TASL Cloudflare 403.
Journals via Crossref add Indian J Gastroenterol, JGH, Hepatology
International, JGH Open, JCAG.

`--full` fetches full text/body where the API exposes it (WP
content.rendered incl. search-ID enrichment, AASLD body, ASGE
Body/Abstract, CSGE description). Extensive live test 2026-12-25:
ASGE true full guideline text 127k-246k chars/item; HKSGE newsletters
33k-49k; AGA guidance 1.1k-4.2k; NASPGHAN/SAGE/PTG/HSG/JSGE/SRGH
0.1k-24k via enrichment; AASLD body ~300; CSGE description 83;
DGVS stub 28-142; EASL CPG links metadata-only; INASL/VVGE/TGD empty
content; ESGE IncompleteRead + APSDE disconnect (fail-soft).
