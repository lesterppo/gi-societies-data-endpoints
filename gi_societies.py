#!/usr/bin/env python3
"""Public reverse-API access to major GI/hepatology societies. Stdlib only.

API-first (WordPress REST / Drupal JSON:API / Sitefinity OData / ESGE page JSON /
RSS), HTML only where no API exists (ACG guidelines page, WGO/BSG indexes).
Public metadata + links only; no login, no paywall circumvention.
Live-verified 2026-12-25. See endpoints.json for the catalog + traps.
"""
import argparse, email.utils, html, json, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
      "Accept": "application/json, application/rss+xml, text/html;q=0.8"}

SOCIETIES = {
    "aga":   ("AGA", "American Gastroenterological Association", "https://gastro.org", "GREEN wp-json"),
    "acg":   ("ACG", "American College of Gastroenterology", "https://gi.org", "YELLOW-GREEN search/feed only; posts/pages 401"),
    "aasld": ("AASLD", "American Association for the Study of Liver Diseases", "https://www.aasld.org", "GREEN Drupal JSON:API"),
    "easl":  ("EASL", "European Association for the Study of the Liver", "https://easl.eu", "GREEN wp-json"),
    "asge":  ("ASGE", "American Society for Gastrointestinal Endoscopy", "https://www.asge.org", "GREEN Sitefinity OData"),
    "esge":  ("ESGE", "European Society of Gastrointestinal Endoscopy", "https://www.esge.com", "GREEN/YELLOW api/live/pages/<slug>"),
    "ueg":   ("UEG", "United European Gastroenterology", "https://ueg.eu", "YELLOW SSR HTML + ajax"),
    "bsg":   ("BSG", "British Society of Gastroenterology", "https://www.bsg.org.uk", "YELLOW Kentico SSR + sitemap"),
    "apasl": ("APASL", "Asian Pacific Association for the Study of the Liver", "https://apasl.info", "YELLOW static PHP"),
    "wgo":   ("WGO", "World Gastroenterology Organisation", "https://www.worldgastroenterology.org", "YELLOW SSR HTML"),
    "ecco":  ("ECCO", "European Crohn's and Colitis Organisation", "https://ecco-ibd.eu", "YELLOW Joomla HTML"),
    "naspghan": ("NASPGHAN", "North American Society for Pediatric GI, Hepatology & Nutrition", "https://naspghan.org", "GREEN wp-json"),
    "jges":  ("JGES", "Japan Gastroenterological Endoscopy Society", "https://www.jges.net", "YELLOW-GREEN feed+guideline page; REST 401"),
    "jsge":  ("JSGE", "Japanese Society of Gastroenterology", "https://www.jsge.or.jp", "GREEN wp-json CPTs"),
    "jsh":   ("JSH", "Japan Society of Hepatology", "https://www.jsh.or.jp", "YELLOW HTML guideline index"),
    "ksg":   ("KSG", "Korean Society of Gastroenterology", "https://www.gastrokorea.org", "YELLOW PHP bbs"),
    "kasl":  ("KASL", "Korean Association for the Study of the Liver", "https://kasl.org", "YELLOW PHP HTML"),
    "hksge": ("HKSGE", "Hong Kong Society of Gastroenterology", "https://www.hksge.org", "GREEN wp-json"),
    "hkasld": ("HKASLD", "Hong Kong Association for the Study of Liver Diseases", "https://www.hkasld.org", "YELLOW Wix sitemap"),
    "csge":  ("CSGE", "Chinese Society of Gastroenterology", "https://www.csge.org.cn", "GREEN Laravel /api (HAR-mapped)"),
    "espghan": ("ESPGHAN", "European Society for Paediatric GI, Hepatology & Nutrition", "https://www.espghan.org", "YELLOW HTML+sitemap"),
    "inasl": ("INASL", "Indian National Association for Study of the Liver", "https://inasl.org.in", "GREEN wp-json clinical_guidelines CPT"),
    "gesa":  ("GESA", "Gastroenterological Society of Australia", "https://www.gesa.org.au", "YELLOW HTML"),
    "thasl": ("THASL", "Thai Association for the Study of the Liver", "https://thasl.org", "GREEN wp-json"),
    "weo":   ("WEO", "World Endoscopy Organization", "https://www.worldendo.org", "YELLOW HTML+sitemap"),
    "cag":   ("CAG", "Canadian Association of Gastroenterology", "https://www.cag-acg.org", "YELLOW HTML guideline library"),
    "apsde": ("APSDE", "Asian-Pacific Society for Digestive Endoscopy", "https://www.apsde.org", "GREEN wp-json"),
    "aha":   ("AHA", "Australasian Hepatology Association", "https://www.hepatologyassociation.com.au", "YELLOW HTML"),
    "isg":   ("ISG", "Indian Society of Gastroenterology", "https://www.isg.org.in", "YELLOW HTML+sitemap"),
    "aocc":  ("AOCC", "Asian Organization for Crohn's and Colitis", "https://aocc-ibd.org", "YELLOW HTML+sitemap"),
    "gat":   ("GAT", "Gastroenterological Association of Thailand", "https://www.gastrothai.net", "YELLOW HTML"),
    "ksge":  ("KSGE", "Korean Society of Gastrointestinal Endoscopy", "https://www.gie.or.kr", "YELLOW HTML; journal Clin Endosc via Crossref"),
    "tasl":  ("TASL", "Taiwan Association for the Study of the Liver", "https://www.tasl.org.tw", "BLOCKED Cloudflare 403 all lanes"),
    "hkibds": ("HKIBDS", "Hong Kong IBD Society", "https://hkibds.org", "GREEN wp-json"),
    "gss":   ("GSS", "Gastroenterological Society of Singapore", "https://gastro.org.sg", "YELLOW wp-json (Gemini VM only; proxy fail here, stale 2022)"),
    "anzgita": ("ANZGITA", "Australia & NZ Gastroenterology International Training Assoc", "https://www.anzgita.org", "YELLOW sitemap"),
    "sage":  ("SAGE", "Sociedad Argentina de Gastroenterologia", "https://sage.org.ar", "GREEN wp-json"),
    "ptg":   ("PTG-E", "Polish Society of Gastroenterology", "https://ptg-e.org.pl", "GREEN wp-json search"),
    "tgd":   ("TGD", "Turkish Gastroenterology Association", "https://tgd.org.tr", "GREEN wp-json"),
    "aeeh":  ("AEEH", "Spanish Association for the Study of the Liver", "https://aeeh.es", "YELLOW-GREEN wp types, search 401"),
    "dgvs":  ("DGVS", "German Society for Gastroenterology", "https://www.dgvs.de", "GREEN wp-json guideline CPT"),
    "spg":   ("SPG", "Portuguese Society of Gastroenterology", "https://www.spg.pt", "GREEN wp-json"),
    "hsg":   ("HSG", "Hellenic Society of Gastroenterology", "https://www.hsg.gr", "GREEN wp-json"),
    "srgh":  ("SRGH", "Romanian Society of Gastroenterology & Hepatology", "https://srgh.ro", "GREEN wp-json search"),
    "vvge":  ("VVGE", "Flemish Society of Gastroenterology", "https://www.vvge.be", "GREEN wp-json"),
    "oeggh": ("OEGGH", "Austrian Society of Gastroenterology & Hepatology", "https://www.oeggh.at", "YELLOW wp empty posts"),
    "nzsg":  ("NZSG", "New Zealand Society of Gastroenterology", "https://www.nzsg.org.nz", "YELLOW sitemap"),
    "sgg":   ("SGG", "Swiss Society of Gastroenterology", "https://sggssg.ch", "YELLOW TYPO3 HTML"),
    "iagh":  ("IAGH", "Iranian Association of Gastroenterology & Hepatology", "https://iagh.org", "YELLOW HTML"),
    "hgd":   ("HGD", "Croatian Gastroenterology Society", "https://hgd.hr", "YELLOW HTML"),
}
WP_BASE = {"aga": "https://gastro.org", "acg": "https://gi.org", "easl": "https://easl.eu",
           "naspghan": "https://naspghan.org", "hksge": "https://www.hksge.org",
           "jsge": "https://www.jsge.or.jp", "inasl": "https://inasl.org.in",
           "thasl": "https://thasl.org", "apsde": "https://www.apsde.org",
           "hkibds": "https://hkibds.org", "gss": "https://gastro.org.sg",
           "sage": "https://sage.org.ar", "ptg": "https://ptg-e.org.pl",
           "tgd": "https://tgd.org.tr", "dgvs": "https://www.dgvs.de",
           "spg": "https://www.spg.pt", "hsg": "https://www.hsg.gr",
           "srgh": "https://srgh.ro", "vvge": "https://www.vvge.be"}
JOURNALS = {
    "gastroenterology": "https://www.gastrojournal.org/current.rss",
    "cgh": "https://www.cghjournal.org/current.rss",
    "jhepatol": "https://www.journal-of-hepatology.eu/current.rss",
    "gut": "https://gut.bmj.com/rss/current.xml",
    "uegjournal": "https://journals.sagepub.com/action/showFeed?ui=0&mi=ehikzz&ai=2b4&jc=ueg&type=etoc&feed=rss",
}
# Blocked publisher feeds (Hepatology Wiley 404, Endoscopy Thieme bot-wall,
# AJG LWW WAF) -> Crossref by ISSN, live-verified 2026-12-25 both VMs.
JOURNAL_ISSN = {"hepatology": "1527-3350", "endoscopy": "1438-8812", "ajg": "1572-0241",
    "jcc": "1873-9946", "jpgn": "1536-4801", "den": "1443-1661", "hepatolres": "1872-034X",
    "clinendosc": "2234-2400", "gutliver": "2005-1212", "clinmolhepatol": "2287-2722",
    "indianjgastro": "0975-0711", "jgh": "1440-1746", "hepatolint": "1936-0541",
    "jghopen": "2397-9070", "jcag": "2515-2092", "intestres": "2093-9949",
    "revespenfermdig": "1130-0108", "turkjgastro": "2148-5607", "przgastro": "1895-5770"}

def fetch(url, timeout=30):
    last = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
    raise last

def fetch_json(url):
    _, txt = fetch(url)
    return json.loads(txt)

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()

def item(society, title, url, date="", kind="", text=""):
    return {"society": society, "title": clean(title), "url": url, "date": (date or "")[:10],
            "kind": kind, "text": clean(text), "text_chars": len(clean(text))}

# ---------- parsers (unit-tested offline) ----------
def parse_wp_posts(data, society, kind="post"):
    return [item(society, d.get("title", {}).get("rendered", ""), d.get("link", ""), d.get("date", ""), kind,
                 (d.get("content") or {}).get("rendered") or (d.get("excerpt") or {}).get("rendered") or "")
            for d in data]

def parse_wp_search(data, society, base=""):
    out = []
    for d in data:
        it = item(society, d.get("title", ""), d.get("url", ""), "", d.get("subtype", ""))
        it["_wp_id"], it["_wp_base"] = d.get("id"), base
        out.append(it)
    return out

def enrich_full(rows):
    """--full: WP search rows are metadata-only; fetch content by id/subtype."""
    for r in rows:
        if r["text_chars"] or not r.get("_wp_id") or not r.get("_wp_base"):
            continue
        subtype = r["kind"] or "posts"
        rest = {"post": "posts", "page": "pages"}.get(subtype, subtype)
        try:
            d = wp(r["_wp_base"], f"{rest}/{r['_wp_id']}?_fields=content,excerpt,date")
            r["text"] = clean((d.get("content") or {}).get("rendered") or (d.get("excerpt") or {}).get("rendered") or "")
            r["text_chars"] = len(r["text"])
            r["date"] = (d.get("date") or "")[:10]
        except Exception:
            pass
    for r in rows:
        r.pop("_wp_id", None); r.pop("_wp_base", None)
    return rows

def parse_jsonapi(data, society, kind):
    out = []
    for d in data.get("data", []):
        a = d.get("attributes", {})
        alias = (a.get("path") or {}).get("alias") or ""
        out.append(item(society, a.get("title", ""), "https://www.aasld.org" + alias, a.get("created", ""), kind,
                        (a.get("body") or {}).get("value") or ""))
    return out

def parse_odata(data, society, kind):
    out = []
    for d in data.get("value", []):
        url = d.get("DoiOrgLink") or ("https://www.asge.org" + (d.get("ItemDefaultUrl") or "/" + d.get("UrlName", "")))
        out.append(item(society, d.get("Title", ""), url, d.get("PublicationDate", ""), kind,
                        d.get("Body") or d.get("Abstract") or ""))
    return out

def parse_rss(txt, society, kind="rss"):
    out = []
    try:
        root = ET.fromstring(txt)
    except ET.ParseError:
        return out
    for el in root.iter():
        if el.tag.endswith("}item") or el.tag == "item":
            t = l = d = ""
            for c in el:
                tag = c.tag.split("}")[-1]
                if tag == "title": t = c.text or ""
                elif tag == "link": l = c.text or ""
                elif tag in ("date", "pubDate"): d = c.text or ""
            if t:
                try:
                    d = email.utils.parsedate_to_datetime(d).date().isoformat()
                except Exception:
                    pass
                out.append(item(society, t, l.strip(), d, kind))
    return out

def parse_crossref(data, society):
    out = []
    for d in data.get("message", {}).get("items", []):
        title = (d.get("title") or [""])[0]
        date = ""
        for key in ("published", "published-online", "published-print", "created"):
            parts = (d.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                date = "-".join(f"{int(x):02d}" if i else str(x) for i, x in enumerate(parts[0]))
                break
        doi = d.get("DOI", "")
        out.append(item(society, title, "https://doi.org/" + doi if doi else d.get("URL", ""), date, "journal-crossref"))
    return out

def parse_csge(data, kind):
    rows = data.get("data") or []
    if isinstance(rows, dict): rows = rows.get("data") or []
    return [item("CSGE", r.get("title", ""), r.get("out_url") or f"https://www.csge.org.cn/#/detail/{r.get('id','')}",
                 (r.get("created_at") or r.get("updated_at") or "")[:10], kind,
                 r.get("description") or "") for r in rows]

def extract_links(txt, base, pattern):
    seen, out = set(), []
    for href in re.findall(r'href="([^"]+)"', txt):
        href = html.unescape(href)
        if re.search(pattern, href, re.I) and href not in seen:
            seen.add(href)
            out.append(urllib.parse.urljoin(base, href))
    return out

def esge_guideline_links(data):
    """Walk ESGE page-JSON tree; collect <a href> in text props + targetName slugs."""
    links = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "targetName" and isinstance(v, str) and v.startswith("/") and "guideline" in v:
                    links.append("https://www.esge.com" + v)
                walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str) and "<a " in o:
            links.extend(extract_links(o, "https://www.esge.com", r"guideline"))
    walk(data)
    return list(dict.fromkeys(links))

# ---------- live fetchers ----------
def wp(base, path):
    return fetch_json(base + "/wp-json/wp/v2/" + path)

FULL = False

def _f(fields):
    return fields + (",content,excerpt" if FULL else "")

def guidelines(soc, n):
    if soc == "aga":
        return parse_wp_posts(wp("https://gastro.org", f"clinical-guidance?per_page={n}&_fields=" + _f("date,title,link") + ""), "AGA", "clinical-guidance")
    if soc == "easl":
        d = wp("https://easl.eu", "pages?slug=clinical-practice-guidelines&_fields=content")
        links = extract_links(d[0]["content"]["rendered"], "https://easl.eu", r"/publication/cpg") if d else []
        return [item("EASL", u.rstrip("/").split("/")[-1].replace("-", " "), u, "", "CPG") for u in links[:n]]
    if soc == "acg":
        _, txt = fetch("https://gi.org/guidelines-test/")
        links = [u for u in extract_links(txt, "https://gi.org", r"\.pdf") if "guideline" in u.lower() or "highlight" in u.lower()]
        return [item("ACG", u.split("/")[-1], u, "", "guideline-pdf") for u in links[:n]]
    if soc == "aasld":
        q = urllib.parse.urlencode({"sort": "-created", "page[limit]": n,
            "fields[node--practice_guidelines_child]": "title,created,path" + (",body" if FULL else "")})
        return parse_jsonapi(fetch_json("https://www.aasld.org/jsonapi/node/practice_guidelines_child?" + q), "AASLD", "practice-guideline")
    if soc == "asge":
        q = urllib.parse.urlencode({"$select": "Title,PublicationDate,UrlName,ItemDefaultUrl,DoiOrgLink" + (",Body,Abstract" if FULL else ""),
            "$orderby": "PublicationDate desc", "$top": n})
        return parse_odata(fetch_json("https://www.asge.org/api/default/practiceguidelines?" + q), "ASGE", "practice-guideline")
    if soc == "esge":
        links = esge_guideline_links(fetch_json("https://www.esge.com/api/live/pages/guidelines"))
        return [item("ESGE", u.rstrip("/").split("/")[-1].replace("-", " "), u, "", "guideline") for u in links[:n]]
    if soc == "wgo":
        _, txt = fetch("https://www.worldgastroenterology.org/guidelines")
        links = extract_links(txt, "https://www.worldgastroenterology.org", r"/guidelines/(global-guidelines|helicobacter)")
        return [item("WGO", u.rstrip("/").split("/")[-1].replace("-", " "), u, "", "global-guideline") for u in links[:n]]
    if soc in ("naspghan", "jsge"):
        q = "guideline" if soc == "naspghan" else "ガイドライン"
        return parse_wp_search(wp(WP_BASE[soc], "search?" + urllib.parse.urlencode({"search": q, "per_page": n})), soc.upper(), WP_BASE[soc])
    if soc == "hksge":
        return parse_wp_posts(wp(WP_BASE[soc], f"news_letter_contents?per_page={n}&_fields=" + _f("date,title,link") + ""), "HKSGE", "newsletter")
    if soc == "jges":
        _, txt = fetch("https://www.jges.net/english/publication/guideline")
        links = extract_links(txt, "https://www.jges.net", r"doi\.org/10\.1111/den")
        return [item("JGES", "JGES guideline " + u.split("/")[-1], u, "", "guideline-doi") for u in links[:n]]
    if soc == "ecco":
        _, txt = fetch("https://ecco-ibd.eu/publications/guidelines")
        links = extract_links(txt, "https://ecco-ibd.eu", r"/publications/(guidelines|consensus|position)")
        return [item("ECCO", u.rstrip("/").split("/")[-1].replace("-", " "), u, "", "guidelines") for u in links[:n]]
    if soc == "jsh":
        _, txt = fetch("https://www.jsh.or.jp/medical/")
        links = extract_links(txt, "https://www.jsh.or.jp", r"guideline")
        return [item("JSH", u.rstrip("/").split("/")[-1].replace("_", " ").replace(".html", ""), u, "", "guideline") for u in links[:n]]
    if soc == "inasl":
        return parse_wp_posts(wp(WP_BASE[soc], f"clinical_guidelines?per_page={n}&_fields=" + _f("date,title,link") + ""), "INASL", "guideline")
    if soc in ("thasl", "apsde"):
        return parse_wp_search(wp(WP_BASE[soc], "search?" + urllib.parse.urlencode({"search": "guideline", "per_page": n})), soc.upper(), WP_BASE[soc])
    if soc == "cag":
        _, txt = fetch("https://www.cag-acg.org/")
        links = extract_links(txt, "https://www.cag-acg.org", r"guideline")
        return [item("CAG", u.rstrip("/").split("/")[-1].replace("-", " ").replace(".html", ""), u, "", "guideline") for u in links[:n]]
    if soc == "csge":
        return parse_csge(fetch_json(f"https://www.csge.org.cn/api/guide/list?page=1&per_page={n}"), "guideline")
    if soc == "dgvs":
        return parse_wp_posts(wp(WP_BASE[soc], f"guideline?per_page={n}&_fields=" + _f("date,title,link") + ""), "DGVS", "guideline")
    if soc in ("sage", "ptg", "tgd", "spg", "hsg", "srgh", "vvge"):
        q = {"sage": "guia", "ptg": "wytyczne", "tgd": "kilavuz", "spg": "guideline",
             "hsg": "guideline", "srgh": "ghid", "vvge": "richtlijn"}[soc]
        return parse_wp_search(wp(WP_BASE[soc], "search?" + urllib.parse.urlencode({"search": q, "per_page": n})), soc.upper(), WP_BASE[soc])
    if soc == "bsg":
        _, txt = fetch("https://www.bsg.org.uk/sitemap.xml")
        urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", txt) if "guideline" in u.lower()]
        return [item("BSG", u.rstrip("/").split("/")[-1].replace("-", " "), u, "", "guideline") for u in urls[:n]]
    return []

def news(soc, n):
    if soc in ("aga", "easl"):
        base = "https://gastro.org" if soc == "aga" else "https://easl.eu"
        return parse_wp_posts(wp(base, f"posts?per_page={n}&_fields=" + _f("date,title,link") + ""), soc.upper(), "news")
    if soc in ("naspghan", "hksge", "inasl", "thasl", "apsde", "hkibds", "gss", "sage", "tgd", "spg", "hsg", "vvge"):
        return parse_wp_posts(wp(WP_BASE[soc], f"posts?per_page={n}&_fields=" + _f("date,title,link") + ""), soc.upper(), "news")
    if soc == "csge":
        return parse_csge(fetch_json(f"https://www.csge.org.cn/api/topic/news?page=1&per_page={n}&topic=1"), "news")
    if soc == "jges":
        _, txt = fetch("https://www.jges.net/feed/")
        return parse_rss(txt, "JGES", "news")[:n]
    if soc == "jsge":
        return parse_wp_posts(wp(WP_BASE[soc], f"conference_post?per_page={n}&_fields=" + _f("date,title,link") + ""), "JSGE", "conference")
    if soc == "acg":
        _, txt = fetch("https://gi.org/feed/")
        return parse_rss(txt, "ACG", "news")[:n]
    if soc == "aasld":
        q = urllib.parse.urlencode({"sort": "-created", "page[limit]": n, "fields[node--article]": "title,created,path" + (",body" if FULL else "")})
        return parse_jsonapi(fetch_json("https://www.aasld.org/jsonapi/node/article?" + q), "AASLD", "news")
    if soc == "asge":
        q = urllib.parse.urlencode({"$select": "Title,PublicationDate,UrlName,ItemDefaultUrl",
            "$orderby": "PublicationDate desc", "$top": n})
        return parse_odata(fetch_json("https://www.asge.org/api/default/newsitems?" + q), "ASGE", "news")
    return []

def events(soc, n):
    if soc == "aga":
        return parse_wp_posts(wp("https://gastro.org", f"ajde_events?per_page={n}&_fields=" + _f("date,title,link") + ""), "AGA", "event")
    if soc == "acg":
        d = fetch_json(f"https://gi.org/wp-json/tribe/events/v1/events?per_page={n}")
        return [item("ACG", e.get("title", ""), e.get("url", ""), e.get("start_date", ""), "event") for e in d.get("events", [])]
    if soc == "aasld":
        q = urllib.parse.urlencode({"sort": "-created", "page[limit]": n, "fields[node--event]": "title,created,path"})
        return parse_jsonapi(fetch_json("https://www.aasld.org/jsonapi/node/event?" + q), "AASLD", "event")
    if soc == "asge":
        q = urllib.parse.urlencode({"$select": "Title,PublicationDate,UrlName,ItemDefaultUrl",
            "$orderby": "PublicationDate desc", "$top": n})
        return parse_odata(fetch_json("https://www.asge.org/api/default/events?" + q), "ASGE", "event")
    if soc == "hksge":
        return parse_wp_posts(wp(WP_BASE[soc], f"sge_events?per_page={n}&_fields=" + _f("date,title,link") + ""), "HKSGE", "event")
    if soc == "inasl":
        return parse_wp_posts(wp(WP_BASE[soc], f"events?per_page={n}&_fields=" + _f("date,title,link") + ""), "INASL", "event")
    if soc in ("thasl", "apsde"):
        return parse_wp_posts(wp(WP_BASE[soc], f"tribe_events?per_page={n}&_fields=" + _f("date,title,link") + ""), soc.upper(), "event")
    if soc == "jsge":
        return parse_wp_posts(wp(WP_BASE[soc], f"conference_post?per_page={n}&_fields=" + _f("date,title,link") + ""), "JSGE", "conference")
    if soc == "esge":
        d = fetch_json("https://www.esge.com/api/live/pages/events")
        return [item("ESGE", d.get("displayTitle") or d.get("title", "Events"), "https://www.esge.com/events", "", "events-page")]
    return []

def search(query, socs, n):
    out = []
    for soc in socs:
        try:
            if soc in WP_BASE:
                out += parse_wp_search(wp(WP_BASE[soc], "search?" + urllib.parse.urlencode({"search": query, "per_page": n})), soc.upper(), WP_BASE[soc])
            elif soc == "aasld":
                q = urllib.parse.urlencode({"filter[title][operator]": "CONTAINS", "filter[title][value]": query, "sort": "-created",
                    "page[limit]": n, "fields[node--article]": "title,created,path" + (",body" if FULL else "")})
                out += parse_jsonapi(fetch_json("https://www.aasld.org/jsonapi/node/article?" + q), "AASLD", "article")
            elif soc == "asge":
                q = urllib.parse.urlencode({"$filter": f"contains(Title,'{query.replace(chr(39), chr(39)*2)}')",
                    "$select": "Title,PublicationDate,UrlName,ItemDefaultUrl,DoiOrgLink" + (",Body,Abstract" if FULL else ""), "$top": n})
                out += parse_odata(fetch_json("https://www.asge.org/api/default/practiceguidelines?" + q), "ASGE", "practice-guideline")
        except Exception as e:
            print(f"# {soc} search failed: {type(e).__name__} {e}", file=sys.stderr)
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["societies", "guidelines", "news", "events", "search", "journals"])
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--society", default="", help="comma list, e.g. aga,easl (default: all supported)")
    ap.add_argument("-n", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--full", action="store_true", help="fetch full text/body where the API exposes it")
    a = ap.parse_args()
    global FULL; FULL = a.full
    if a.cmd == "societies":
        rows = [item(v[0], v[1], v[2], "", v[3]) for v in SOCIETIES.values()]
    elif a.cmd == "journals":
        names = [a.query] if a.query else list(JOURNALS) + list(JOURNAL_ISSN)
        rows = []
        for name in names:
            try:
                if name in JOURNAL_ISSN:
                    q = urllib.parse.urlencode({"filter": f"issn:{JOURNAL_ISSN[name]}",
                        "rows": a.n, "sort": "published", "order": "desc",
                        "select": "title,DOI,published,container-title"})
                    rows += parse_crossref(fetch_json("https://api.crossref.org/works?" + q), name)
                else:
                    _, txt = fetch(JOURNALS[name])
                    rows += parse_rss(txt, name, "journal")[:a.n]
            except Exception as e:
                print(f"# {name} failed: {e}", file=sys.stderr)
    elif a.cmd == "search":
        socs = a.society.split(",") if a.society else ["aga", "acg", "easl", "aasld", "asge", "naspghan", "hksge", "jsge"]
        rows = search(a.query, socs, a.n)
    else:
        fn = {"guidelines": guidelines, "news": news, "events": events}[a.cmd]
        socs = a.society.split(",") if a.society else list(SOCIETIES)
        rows = []
        for soc in socs:
            try:
                rows += fn(soc, a.n)
                if a.full:
                    rows = enrich_full(rows)
            except Exception as e:
                print(f"# {soc} {a.cmd} failed: {type(e).__name__} {e}", file=sys.stderr)
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
    else:
        for r in rows:
            print(f"[{r['society']}] {r['date']} {r['title']}\n    {r['url']}")
            if a.full:
                print(f"    text_chars={r['text_chars']} :: {r['text'][:300]}")
        print(f"# {len(rows)} items", file=sys.stderr)

if __name__ == "__main__":
    main()
