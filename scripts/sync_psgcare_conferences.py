"""
PSG CARE Conference Sync
========================
Reads the conference table at https://psgcare.org/conference/ and writes
data/conferences.json, which the home page ("Department Announcements &
Flagship Events") renders.

For every event it records:
  - title, start/end date, organiser, publisher (IEEE / Springer / EAI ...)
  - website_url        official conference site (if the row has one)
  - brochure_url       brochure / poster PDF (if the row has one)
  - publication_url    where the publication lives (IEEE Xplore for IEEE
                       events; the IEEE Xplore link from the row if present,
                       otherwise an IEEE Xplore search for the title)
  - poster_image       images/conferences/<slug>.jpg, made from page 1 of the
                       brochure PDF (or the website's og:image) - upcoming only

The page itself filters out events that already ended, so the site stays
correct even between syncs. Run manually or via
.github/workflows/sync-conferences.yml.

    python scripts/sync_psgcare_conferences.py
"""

import io
import json
import os
import re
import sys
import hashlib
import urllib.parse
from datetime import date, datetime, timezone

import requests
from bs4 import BeautifulSoup

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None
try:
    from PIL import Image
except ImportError:
    Image = None

SOURCE_URL = "https://psgcare.org/conference/"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT_DIR, "data", "conferences.json")
POSTER_DIR = os.path.join(ROOT_DIR, "images", "conferences")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PSG-CSE-Digital-Hub-Sync/1.0)"}

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}

PUBLISHERS = [  # (label, regex)
    ("IEEE", r"\bIEEE\b"),
    ("Springer", r"\bSpringer\b|LNICST"),
    ("EAI", r"\bEAI\b"),
    ("AIP", r"\bAIP\b"),
    ("Web of Science", r"Web of Science|\bWoS\b"),
    ("ABDC", r"\bABDC\b"),
    ("Scopus", r"\bScopus\b"),
    ("ISBN", r"\bISBN\b"),
]


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def clean(text):
    t = re.sub(r"\s+", " ", (text or "").replace("\xa0", " ")).strip()
    return re.sub(r"\b(\d{1,2}) (st|nd|rd|th)\b", r"\1\2", t)  # "2 nd" from <sup> -> "2nd"


def clean_url(href):
    href = (href or "").strip().strip("\"'").replace("&quot;", "").replace("&amp;", "&")
    href = re.sub(r"[\"'”“]+$", "", href).strip()
    if not href or href.startswith(("#", "javascript:", "mailto:")):
        return ""
    return urllib.parse.urljoin(SOURCE_URL, href)


def parse_dates(text):
    """'28 & 29 Sep 2026' / '31 Aug-1 Sep 2023' / '8-10 Jul 2026' -> (start, end) ISO strings."""
    t = clean(text).replace("–", "-").replace("—", "-").replace("&", " ").replace(",", " ")
    t = re.sub(r"\b(to|and)\b", " ", t, flags=re.I)
    items = re.findall(r"(\d{1,2})(?:st|nd|rd|th)?\s*-?\s*([A-Za-z]{3,9})?\.?\s*(\d{4})?", t)
    items = [(int(d), m[:3].lower() if m else None, int(y) if y else None) for d, m, y in items]
    items = [i for i in items if 1 <= i[0] <= 31]
    if not items:
        return None, None
    # fill month / year backwards from the last item
    month = year = None
    filled = []
    for d, m, y in reversed(items):
        month = MONTHS.get(m) if m in MONTHS else month
        year = y or year
        filled.append((d, month, year))
    filled.reverse()
    try:
        start = date(filled[0][2], filled[0][1], filled[0][0])
        end = date(filled[-1][2], filled[-1][1], filled[-1][0])
    except (TypeError, ValueError):
        return None, None
    if end < start:
        end = start
    return start.isoformat(), end.isoformat()


def detect_publisher(*texts):
    blob = " ".join(texts)
    for label, rx in PUBLISHERS:
        if re.search(rx, blob, re.I):
            return label
    return ""


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]
    return s or hashlib.md5(text.encode()).hexdigest()[:10]


def short_name(title):
    """Pull an acronym like IC(SEC)2-2026 or ICSSICC-26 out of the title if present."""
    m = re.search(r"\b(IC\([A-Z]+\)\d*)\s*-\s*(20\d{2})", title)  # e.g. IC(SEC)2 -2026
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    m = re.search(r"\b([A-Z][A-Za-z]*(?:\([A-Za-z]+\))?[A-Za-z0-9]*[- ]?(?:20)?\d{2})\b", title)
    return m.group(1) if m and len(m.group(1)) >= 4 else ""


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def parse_table(html):
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    header = None
    for tr in soup.select("table tr"):
        cells = tr.find_all(["td", "th"])
        if len(cells) < 3:
            continue
        texts = [clean(c.get_text(" ")) for c in cells]
        if header is None and any(re.fullmatch(r"date", t, re.I) for t in texts):
            header = [t.lower() for t in texts]
            continue
        rows.append((cells, texts, header))
    return rows


def col(header, texts, *names):
    if not header:
        return ""
    for i, h in enumerate(header):
        if any(n in h for n in names) and i < len(texts):
            return texts[i]
    return ""


def build_event(cells, texts, header):
    date_txt = col(header, texts, "date") or next(
        (t for t in texts if re.search(r"\d{1,2}.*[A-Za-z]{3}.*\d{4}", t) and len(t) < 40), "")
    start, end = parse_dates(date_txt)
    if not start:
        return None

    title = col(header, texts, "title", "conference", "event")
    organiser = col(header, texts, "department", "institution", "organi")
    proceedings = col(header, texts, "proceeding", "publish")
    remarks = col(header, texts, "remark")
    if not title:  # headerless fallback: longest non-date cell
        rest = [t for t in texts if t != date_txt]
        title = max(rest, key=len) if rest else ""
        organiser = organiser or next((t for t in rest if t != title), "")
    if not title:
        return None

    links = []
    for a in (a for c in cells for a in c.find_all("a", href=True)):
        url = clean_url(a["href"])
        if url and url not in [l["url"] for l in links]:
            links.append({"url": url, "label": clean(a.get_text(" "))})

    website = brochure = ieee_url = publisher_url = ""
    for l in links:
        u = l["url"].lower()
        if "ieeexplore.ieee.org" in u:
            ieee_url = ieee_url or l["url"]
        elif any(h in u for h in ("link.springer.com", "eudl.eu", "aip.scitation", "pubs.aip.org")):
            publisher_url = publisher_url or l["url"]
        elif u.split("?")[0].endswith((".pdf", ".jpg", ".jpeg", ".png")) or "drive.google.com/file" in u:
            brochure = brochure or l["url"]
        elif urllib.parse.urlparse(u).path.rstrip("/") != "/conference" or urllib.parse.urlparse(u).netloc != "psgcare.org":
            website = website or l["url"]

    publisher = detect_publisher(proceedings, remarks) or ("IEEE" if re.search(r"\bIEEE\b", title) else "")

    publication_url, publication_kind = "", ""
    if publisher == "IEEE":
        if ieee_url:
            publication_url, publication_kind = ieee_url, "ieee-xplore"
        else:
            q = urllib.parse.quote(title)
            publication_url = f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={q}"
            publication_kind = "ieee-search"
    elif publisher_url:
        publication_url, publication_kind = publisher_url, "publisher"

    return {
        "id": slugify(f"{short_name(title) or title}-{start}"),
        "title": title,
        "short_name": short_name(title),
        "organiser": organiser,
        "start_date": start,
        "end_date": end,
        "date_label": clean(date_txt),
        "publisher": publisher,
        "proceedings": proceedings or remarks,
        "website_url": website,
        "brochure_url": brochure,
        "publication_url": publication_url,
        "publication_kind": publication_kind,
        "page_url": website or brochure or SOURCE_URL,
        "poster_image": "",
    }


# --------------------------------------------------------------------------- #
# posters
# --------------------------------------------------------------------------- #
def save_jpeg(img_bytes, path):
    if Image is None:
        return False
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    img.thumbnail((640, 900))
    img.save(path, "JPEG", quality=82, optimize=True)
    return True


def poster_from_pdf(url, path):
    if fitz is None:
        return False
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    if len(r.content) > 30 * 1024 * 1024:
        return False
    doc = fitz.open(stream=r.content, filetype="pdf")
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
    return save_jpeg(pix.tobytes("png"), path)


def poster_from_og(url, path):
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    m = BeautifulSoup(r.text, "html.parser").find("meta", property="og:image")
    if not m or not m.get("content"):
        return False
    img = requests.get(urllib.parse.urljoin(url, m["content"]), headers=HEADERS, timeout=30)
    img.raise_for_status()
    return save_jpeg(img.content, path)


def make_poster(ev):
    os.makedirs(POSTER_DIR, exist_ok=True)
    rel = f"images/conferences/{ev['id']}.jpg"
    path = os.path.join(ROOT_DIR, rel)
    if os.path.exists(path):
        return rel
    for fn, url in ((poster_from_pdf, ev["brochure_url"]), (poster_from_og, ev["website_url"])):
        if not url or (fn is poster_from_pdf and not url.lower().split("?")[0].endswith(".pdf")):
            continue
        try:
            if fn(url, path):
                return rel
        except Exception as exc:  # network / bad PDF: try the next source
            print(f"  poster via {fn.__name__} failed for {ev['id']}: {exc}")
    return ""


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    print(f"Fetching {SOURCE_URL}")
    r = requests.get(SOURCE_URL, headers=HEADERS, timeout=45)
    r.raise_for_status()

    events = []
    for cells, texts, header in parse_table(r.text):
        ev = build_event(cells, texts, header)
        if ev:
            events.append(ev)

    # Never wipe good data because the page layout changed or the fetch was partial.
    if len(events) < 5:
        print(f"ERROR: parsed only {len(events)} events - page layout may have changed. "
              f"Keeping existing data/conferences.json.")
        sys.exit(1)

    seen, unique = set(), []
    for ev in events:
        if ev["id"] not in seen:
            seen.add(ev["id"])
            unique.append(ev)
    events = sorted(unique, key=lambda e: e["start_date"], reverse=True)

    today = date.today().isoformat()
    keep = set()
    for ev in events:
        if ev["end_date"] >= today:
            ev["poster_image"] = make_poster(ev)
            if ev["poster_image"]:
                keep.add(os.path.basename(ev["poster_image"]))

    # drop posters of events that are no longer upcoming
    if os.path.isdir(POSTER_DIR):
        for f in os.listdir(POSTER_DIR):
            if f.endswith(".jpg") and f not in keep:
                os.remove(os.path.join(POSTER_DIR, f))

    payload = {
        "source": SOURCE_URL,
        "last_synced_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_events": len(events),
        "upcoming_events": sum(1 for e in events if e["end_date"] >= today),
        "events": events,
    }
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    print(f"Wrote {len(events)} events ({payload['upcoming_events']} upcoming) to {DATA_PATH}")


if __name__ == "__main__":
    main()