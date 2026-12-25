import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import gi_societies as g

def test_wp_posts():
    rows = g.parse_wp_posts([{"date":"2026-12-14T12:57:30","link":"https://gastro.org/x/","title":{"rendered":"MetALD &amp; guidance"}}], "AGA", "clinical-guidance")
    assert rows[0]["title"] == "MetALD & guidance" and rows[0]["date"] == "2026-12-14"

def test_wp_search():
    rows = g.parse_wp_search([{"title":"H. pylori","url":"https://gi.org/y","subtype":"page"}], "ACG")
    assert rows[0]["kind"] == "page"

def test_jsonapi():
    data = {"data":[{"attributes":{"title":"Hepatitis B","created":"2025-10-27T23:41:46+00:00","path":{"alias":"/hepatitis-b"}}}]}
    rows = g.parse_jsonapi(data, "AASLD", "practice-guideline")
    assert rows[0]["url"] == "https://www.aasld.org/hepatitis-b"

def test_odata_doi_preferred():
    data = {"value":[{"Title":"Polyp guideline","PublicationDate":"2021-01-21T00:00:00Z","UrlName":"x","ItemDefaultUrl":"/x","DoiOrgLink":"https://doi.org/10.1/abc"}]}
    assert g.parse_odata(data, "ASGE", "g")[0]["url"] == "https://doi.org/10.1/abc"

def test_rss_rdf():
    txt = """<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">
    <item><title>Paper A</title><link>https://example.org/a</link><dc:date>2026-12-01</dc:date></item></rdf:RDF>"""
    rows = g.parse_rss(txt, "gut")
    assert rows[0]["title"] == "Paper A" and rows[0]["date"] == "2026-12-01"

def test_esge_links():
    data = {"content":{"children":[{"properties":{"text":'<a href="/peptic-ulcer-bleeding-guideline">x</a>'},"targetName":"/sedation-guideline"}]}}
    links = g.esge_guideline_links(data)
    assert "https://www.esge.com/peptic-ulcer-bleeding-guideline" in links
    assert "https://www.esge.com/sedation-guideline" in links

def test_catalog_valid():
    d = json.loads((Path(__file__).parent.parent / "endpoints.json").read_text())
    assert len(d["endpoints"]) >= 12
    assert all(e["url"].startswith("https://") for e in d["endpoints"])

def test_crossref():
    data = {"message": {"items": [{"title": ["Paper B"], "DOI": "10.1097/hep.0001",
            "published": {"date-parts": [[2026, 12, 3]]}}]}}
    rows = g.parse_crossref(data, "hepatology")
    assert rows[0]["url"] == "https://doi.org/10.1097/hep.0001"
    assert rows[0]["date"] == "2026-12-03"

def test_csge():
    data = {"data": {"data": [{"id": 1086, "title": "指南共识", "created_at": "2024-10-31 10:00:00"}]}}
    rows = g.parse_csge(data, "guideline")
    assert rows[0]["date"] == "2024-10-31" and "1086" in rows[0]["url"]

def test_full_text_parsers():
    import gi_societies as g
    rows = g.parse_wp_posts([{"title": {"rendered": "T"}, "link": "u", "date": "2026-01-01",
                              "content": {"rendered": "<p>Hello guideline</p>"}}], "AGA")
    assert rows[0]["text"] == "Hello guideline" and rows[0]["text_chars"] == 15
    rows = g.parse_odata({"value": [{"Title": "G", "Body": "<p>Full text</p>"}]}, "ASGE", "g")
    assert rows[0]["text"] == "Full text"
    rows = g.parse_csge({"data": {"data": [{"title": "T", "description": "摘要"}]}}, "g")
    assert rows[0]["text"] == "摘要"
