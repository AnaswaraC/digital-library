"""
Automated Official PSG Tech CSE Faculty Synchronization Engine
Fetches live faculty directory, photos, designations, AU-FIN, AICTE ID,
qualifications, joining dates, emails, research areas, journals, conferences,
patents, books, projects, awards, and PhD guidance directly from https://www.psgtech.edu/.

Designed to run both manually and automatically via GitHub Actions on schedule,
keeping data/faculty.json, images/faculty/*, and data/sync_meta.json synchronized
with the official PSG College of Technology portal.
"""

import io
import os
import re
import ssl
import json
import time
import shutil
import subprocess
import urllib.parse
from datetime import datetime, timezone
import requests
from requests.adapters import HTTPAdapter
from bs4 import BeautifulSoup
try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None
    ImageOps = None

BASE_URL = "https://www.psgtech.edu"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")
PHOTO_DIR = os.path.join(ROOT_DIR, "images", "faculty")
FACULTY_JSON_PATH = os.path.join(DATA_DIR, "faculty.json")
SYNC_META_PATH = os.path.join(DATA_DIR, "sync_meta.json")
CURL_BIN = shutil.which("curl.exe") or shutil.which("curl")


class WeakDHAdapter(HTTPAdapter):
    """Custom HTTPS adapter enabling OpenSSL SECLEVEL=1 for psgtech.edu compatibility across Python 3.11+."""
    def init_poolmanager(self, *args, **kwargs):
        ctx = ssl.create_default_context()
        ctx.set_ciphers("DEFAULT@SECLEVEL=1")
        kwargs["ssl_context"] = ctx
        return super().init_poolmanager(*args, **kwargs)


def create_session() -> requests.Session:
    s = requests.Session()
    s.mount("https://", WeakDHAdapter(pool_connections=10, pool_maxsize=10))
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    })
    return s


def normalize_name_key(name: str) -> str:
    """Normalize honorifics, spacing, and initials for reliable matching across pages."""
    s = (name or "").strip().lower()
    s = re.sub(r"^(dr|mr|ms|mrs|prof)\.?\s*", "", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    return s


def http_get_bytes(session: requests.Session, url: str, referer: str = None, retries: int = 3, timeout: int = 18) -> bytes:
    headers = {"Referer": referer} if referer else {}
    for attempt in range(retries):
        try:
            resp = session.get(url, headers=headers, timeout=timeout)
            if resp.status_code == 200 and resp.content:
                return resp.content
            if resp.status_code == 404:
                return b""
        except Exception:
            pass
        time.sleep(0.8 * (attempt + 1))

    # Optional curl fallback for flaky edge connections
    if CURL_BIN:
        try:
            res = subprocess.run(
                [CURL_BIN, "-sL", "--retry", "2", "--max-time", str(timeout), url],
                capture_output=True, timeout=timeout + 5
            )
            if res.returncode == 0 and res.stdout:
                return res.stdout
        except Exception:
            pass
    return b""


def http_request(session: requests.Session, url: str, post_data: dict = None, referer: str = None,
                 retries: int = 3, timeout: int = 20) -> str:
    headers = {"Referer": referer} if referer else {}
    for attempt in range(retries):
        try:
            if post_data is not None:
                resp = session.post(url, data=post_data, headers=headers, timeout=timeout)
            else:
                resp = session.get(url, headers=headers, timeout=timeout)
            if resp.status_code == 200 and resp.text:
                return resp.text
        except Exception:
            pass
        time.sleep(0.8 * (attempt + 1))
    return ""


def split_multiline_tag(tag) -> list:
    """Extract clean items separated by <br> or newlines inside a BeautifulSoup element."""
    if not tag:
        return []
    for br in tag.find_all("br"):
        br.replace_with("\n")
    items = []
    for line in tag.get_text("\n").splitlines():
        clean = re.sub(r"\s+", " ", line).strip()
        if clean and clean not in {"-", "-Select-", "NA"}:
            items.append(clean)
    return items


def calc_experience_from_doj(doj_str: str, academic_exp: list) -> str:
    """Compute human-readable experience duration from official Date of Joining."""
    dates = []
    for candidate in [doj_str] + (academic_exp or []):
        if not candidate:
            continue
        for m in re.finditer(r"(\d{2})[-/](\d{2})[-/](\d{4})", candidate):
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            try:
                dates.append(datetime(y, mo, d))
            except ValueError:
                pass
    if not dates:
        return "Faculty Member"
    earliest = min(dates)
    now = datetime.now()
    months = (now.year - earliest.year) * 12 + (now.month - earliest.month)
    years = months // 12
    rem_months = months % 12
    if years >= 1:
        return f"{years}+ Years" if years >= 2 else (f"1 Year {rem_months} Mos" if rem_months else "1 Year")
    if rem_months >= 1:
        return f"{rem_months} Months"
    return "Joined " + earliest.strftime("%b %Y")


def build_category(designation: str) -> str:
    d = (designation or "").lower()
    if "associate" in d:
        return "assoc"
    if "assistant" in d:
        return "asst"
    if "professor" in d:
        return "prof"
    return "asst"


def parse_faculty_details_cse(session: requests.Session) -> list:
    """Fetch canonical S.No., AU-FIN, AICTE ID, Name, Designation, Photo path from facultyDetails.php (CSE)."""
    html = http_request(session, f"{BASE_URL}/facultyDetails.php", post_data={"department": "CSE", "search": ""})
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for tr in soup.select("table.faculty-table tr"):
        tds = tr.find_all("td")
        if len(tds) < 6:
            continue
        sno = tds[0].get_text(" ", strip=True)
        if not sno.isdigit():
            continue
        au_fin = tds[1].get_text(" ", strip=True)
        aicte_id = tds[2].get_text(" ", strip=True)
        name = re.sub(r"\s+", " ", tds[3].get_text(" ", strip=True))
        designation = re.sub(r"\s+", " ", tds[4].get_text(" ", strip=True))
        img = tds[5].find("img")
        img_src = img.get("src", "").strip() if img else ""
        fac_code = img_src.rstrip("/").split("/")[-1] if img_src else ""
        photo_url = urllib.parse.urljoin(f"{BASE_URL}/", img_src.lstrip("../")) if img_src else ""
        results.append({
            "sno": int(sno),
            "auFin": au_fin,
            "aicteId": aicte_id,
            "name": name,
            "designation": designation,
            "fac_code": fac_code,
            "photo_source_url": photo_url,
        })
    return results


def init_cse_session(session: requests.Session):
    http_request(session, f"{BASE_URL}/department_session.php", post_data={"dept_code": "CSE"}, referer=f"{BASE_URL}/index.php")
    http_request(session, f"{BASE_URL}/department_page.php", referer=f"{BASE_URL}/index.php")


def parse_prografac(session: requests.Session) -> tuple:
    """Return (faculty_array dict id->name, stream_map norm_name->stream)."""
    html = http_request(session, f"{BASE_URL}/prografac.php", referer=f"{BASE_URL}/department_page.php")
    soup = BeautifulSoup(html, "html.parser")
    m = re.search(r"var\s+faculty_array\s*=\s*(\{.*?\});", html, re.S)
    faculty_array = json.loads(m.group(1)) if m else {}

    stream_map = {}
    current_stream = "B.E Computer Science and Engineering"
    for el in soup.find_all(["h5", "div"]):
        if el.name == "h5":
            heading = el.get_text(" ", strip=True)
            if "Computer Science" in heading or "Visiting" in heading:
                current_stream = heading.replace("(Self-Supporting)", "").strip()
        elif el.name == "div" and "profile" in (el.get("class") or []):
            nm = el.get_text(" ", strip=True)
            stream_map[normalize_name_key(nm)] = current_stream
    return faculty_array, stream_map


def parse_prg_adm(session: requests.Session) -> dict:
    """Extract Head (i/c) and Programme Coordinators from prg_adm.php."""
    html = http_request(session, f"{BASE_URL}/prg_adm.php", referer=f"{BASE_URL}/department_page.php")
    soup = BeautifulSoup(html, "html.parser")
    roles = {}
    tables = soup.find_all("table")
    for idx, tbl in enumerate(tables):
        for tr in tbl.find_all("tr")[1:]:
            cols = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            if len(cols) >= 2:
                if idx == 0:
                    roles[normalize_name_key(cols[0])] = "Head (i/c) of the Department"
                else:
                    roles[normalize_name_key(cols[1])] = f"Programme Coordinator — {cols[0]}"
    return roles


def parse_fac_publications_links(session: requests.Session) -> dict:
    """Extract Google Scholar, Scopus, IRINS, ORCID links from fac_publications.php."""
    html = http_request(session, f"{BASE_URL}/fac_publications.php", referer=f"{BASE_URL}/department_page.php")
    soup = BeautifulSoup(html, "html.parser")
    links_map = {}
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 4:
            continue
        name = tds[1].get_text(" ", strip=True)
        if not name or name.lower() == "name":
            continue
        key = normalize_name_key(name)
        entry = links_map.setdefault(key, {})
        for td in tds[2:]:
            for a in td.find_all("a", href=True):
                href = a["href"].strip()
                txt = a.get_text(" ", strip=True)
                val = href if href.startswith("http") else txt
                if "scholar.google" in val:
                    entry["scholar_url"] = val
                elif "scopus.com" in val:
                    entry["scopus_url"] = val
                    m_sc = re.search(r"authorId=(\d+)", val)
                    if m_sc:
                        entry["scopus_id"] = m_sc.group(1)
                elif "irins" in val:
                    entry["irins_url"] = val
                elif "orcid.org" in val or re.match(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$", txt):
                    entry["orcid_id"] = txt if "orcid.org" not in val else val.rstrip("/").split("/")[-1]
    return links_map


def parse_dept_projects(session: requests.Session) -> list:
    """Fetch department-level projects table (includes From, To, Status) for enrichment."""
    html = http_request(session, f"{BASE_URL}/projects.php", referer=f"{BASE_URL}/department_page.php")
    soup = BeautifulSoup(html, "html.parser")
    projects = []
    for tr in soup.find_all("tr"):
        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        if len(tds) >= 8 and tds[0].isdigit():
            projects.append({
                "pi": tds[1],
                "co_pi": tds[2],
                "title": tds[3],
                "agency": tds[4],
                "from": tds[5],
                "to": tds[6],
                "status": tds[7],
            })
    return projects


def parse_facgen_and_detailed(fac_id: str, session: requests.Session) -> dict:
    """Fetch facgen.php + detailed_profile.php for one faculty ID."""
    http_request(session, f"{BASE_URL}/get_param.php", post_data={"fac_id": fac_id}, referer=f"{BASE_URL}/prografac.php")
    facgen_html = http_request(session, f"{BASE_URL}/facgen.php", referer=f"{BASE_URL}/prografac.php")
    soup = BeautifulSoup(facgen_html, "html.parser")

    data = {
        "fac_code": "",
        "doj": "",
        "email": "",
        "scholar_url": "",
        "scopus_url": "",
        "scopus_id": "",
        "linkedin_url": "",
        "qualifications": [],
    }

    m_code = re.search(r'var\s+fac_code\s*=\s*"([^"]+)"', facgen_html)
    if m_code:
        data["fac_code"] = m_code.group(1).strip()

    img = soup.find("img", src=re.compile(r"educms/upload/faculty/"))
    if img and not data["fac_code"]:
        data["fac_code"] = img["src"].rstrip("/").split("/")[-1]

    h1 = soup.find("h1")
    profile_container = h1.parent if h1 else soup
    full_lines = [re.sub(r"\s+", " ", ln).strip() for ln in profile_container.get_text("\n").splitlines() if ln.strip()]

    in_qual = False
    cur_items = []
    for ln in full_lines:
        if ln.startswith("Date of Joining:"):
            data["doj"] = ln.replace("Date of Joining:", "").strip()
            continue
        if "Educational Qualification" in ln:
            in_qual = True
            continue
        if in_qual and any(stop in ln for stop in ["Contact Information", "Google Scholar", "Research Scholar", "Personal Profile", "Click here for detailed"]):
            in_qual = False
            continue
        if in_qual:
            if ln.startswith("Supervisor:") and cur_items:
                cur_items[-1]["supervisor"] = ln.replace("Supervisor:", "").strip()
            elif " - " in ln:
                cur_items.append({"raw": ln, "supervisor": ""})
            elif cur_items:
                cur_items[-1]["raw"] += " " + ln
            else:
                cur_items.append({"raw": ln, "supervisor": ""})
    data["qualifications"] = cur_items

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        low = href.lower()
        if low.startswith("mailto:") and "psgtech.ac.in" in low and not any(g in low for g in ["principal@", "placement@", "office@"]):
            data["email"] = href.replace("mailto:", "").strip()
        elif "scholar.google" in low:
            data["scholar_url"] = href
        elif "scopus.com" in low:
            data["scopus_url"] = href
            m_sc = re.search(r"authorId=(\d+)", href)
            if m_sc:
                data["scopus_id"] = m_sc.group(1)
        elif "linkedin.com/in/" in low:
            data["linkedin_url"] = href

    detailed = {
        "in_brief": "",
        "subject_expertise": [],
        "research_areas": [],
        "academic_experience": [],
        "memberships": [],
        "patents": [],
        "journals": [],
        "conferences": [],
        "books": [],
        "contributions": [],
        "awards": [],
        "phd_guidance": [],
        "projects": [],
        "programmes_organised_count": 0,
        "programmes_attended_count": 0,
    }

    if data["fac_code"]:
        http_request(session, f"{BASE_URL}/get_param.php", post_data={"fac_code": data["fac_code"]}, referer=f"{BASE_URL}/facgen.php")
        dp_html = http_request(session, f"{BASE_URL}/detailed_profile.php", referer=f"{BASE_URL}/facgen.php")
        dp_soup = BeautifulSoup(dp_html, "html.parser")

        # Fallback extraction of email/links from detailed_profile.php
        if not data["email"]:
            m_mail = re.search(r"Contact Information:\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", dp_soup.get_text(" ", strip=True))
            if m_mail:
                data["email"] = m_mail.group(1).strip()

        for cv in dp_soup.find_all("div", class_="cv-item"):
            h3 = cv.find("h3")
            p = cv.find("p")
            if not h3:
                continue
            title = h3.get_text(" ", strip=True).lower()
            if "in brief" in title:
                detailed["in_brief"] = re.sub(r"\s+", " ", p.get_text(" ", strip=True)) if p else ""
            elif "subject expertise" in title:
                detailed["subject_expertise"] = split_multiline_tag(p)
            elif "research area" in title:
                detailed["research_areas"] = split_multiline_tag(p)

        h4_acad = dp_soup.find("h4", string=re.compile(r"^\s*Academic\s*$", re.I))
        if h4_acad:
            sib_texts = []
            for sib in h4_acad.next_siblings:
                if getattr(sib, "name", None) in {"h3", "h2", "h4"}:
                    break
                txt = sib.get_text("\n") if hasattr(sib, "get_text") else str(sib)
                sib_texts.append(txt)
            for ln in "\n".join(sib_texts).splitlines():
                clean = re.sub(r"\s+", " ", ln).strip()
                if clean and clean not in {"-", "Academic"}:
                    detailed["academic_experience"].append(clean)

        h3_mem = dp_soup.find("h3", string=re.compile(r"Membership", re.I))
        if h3_mem:
            sib_texts = []
            for sib in h3_mem.next_siblings:
                if getattr(sib, "name", None) in {"h3", "h2", "table"}:
                    break
                txt = sib.get_text("\n") if hasattr(sib, "get_text") else str(sib)
                sib_texts.append(txt)
            for ln in "\n".join(sib_texts).splitlines():
                clean = re.sub(r"\s+", " ", ln).strip()
                if clean:
                    detailed["memberships"].append(clean)

        for tbl in dp_soup.find_all("table"):
            prev_h3 = tbl.find_previous("h3")
            sec = prev_h3.get_text(" ", strip=True).lower() if prev_h3 else ""
            rows = tbl.find_all("tr")
            if len(rows) < 2:
                continue
            for tr in rows[1:]:
                cols = [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]
                if not cols or (len(cols) == 1 and not cols[0]):
                    continue

                if "patent" in sec and len(cols) >= 8:
                    detailed["patents"].append({
                        "role": cols[1],
                        "application_no": cols[2],
                        "title": cols[3],
                        "level": cols[4],
                        "registered_with": cols[5],
                        "year": int(cols[6]) if cols[6].isdigit() else cols[6],
                        "status": cols[7] or "Published",
                    })
                elif "journal" in sec and len(cols) >= 5:
                    yr = int(cols[3]) if cols[3].isdigit() else cols[3]
                    q_enc = urllib.parse.quote_plus(cols[2])
                    detailed["journals"].append({
                        "journal": cols[1],
                        "title": cols[2],
                        "year": yr,
                        "role": cols[4],
                        "volume": cols[5] if len(cols) > 5 else "",
                        "indexing": "Peer-Reviewed Journal",
                        "url": f"https://scholar.google.com/scholar?q={q_enc}",
                    })
                elif "conference" in sec and len(cols) >= 5:
                    yr_match = re.search(r"(\d{4})", cols[3])
                    yr = int(yr_match.group(1)) if yr_match else cols[3]
                    q_enc = urllib.parse.quote_plus(cols[2])
                    detailed["conferences"].append({
                        "conference": cols[1],
                        "title": cols[2],
                        "date": cols[3],
                        "year": yr,
                        "role": cols[4],
                        "venue": cols[5] if len(cols) > 5 and cols[5] != "-Select-" else "Conference Proceedings",
                        "url": f"https://scholar.google.com/scholar?q={q_enc}",
                    })
                elif "book" in sec and len(cols) >= 5:
                    yr = int(cols[3]) if cols[3].isdigit() else cols[3]
                    detailed["books"].append({
                        "publisher": cols[1],
                        "title": cols[2],
                        "year": yr,
                        "role": cols[4],
                        "edition": cols[5] if len(cols) > 5 else "",
                    })
                elif "contribution" in sec and len(cols) >= 5:
                    yr_match = re.search(r"(\d{4})", cols[4])
                    detailed["contributions"].append({
                        "title": cols[1],
                        "author": cols[2],
                        "nature": cols[3],
                        "date": cols[4],
                        "year": int(yr_match.group(1)) if yr_match else "",
                    })
                elif "organised" in sec:
                    detailed["programmes_organised_count"] += 1
                elif "attended" in sec:
                    detailed["programmes_attended_count"] += 1
                elif "award" in sec and len(cols) >= 4:
                    detailed["awards"].append({
                        "title": cols[1],
                        "awarded_by": cols[2],
                        "date": cols[3],
                    })
                elif "doctoral" in sec and len(cols) >= 4:
                    detailed["phd_guidance"].append({
                        "candidate": cols[1],
                        "thesis": cols[2],
                        "date": cols[3],
                    })
                elif "sponsored research projects" in sec and len(cols) >= 4:
                    detailed["projects"].append({
                        "title": cols[1],
                        "agency": cols[2],
                        "role": cols[3],
                        "status": "PSG Tech Official Record",
                    })

    return {**data, **detailed}


def download_faculty_photo(photo_url: str, fac_code: str, session: requests.Session) -> str:
    """Download and optimize faculty photo into images/faculty/<fac_code>.jpg (~15-40KB)."""
    if not photo_url or not fac_code:
        return ""
    os.makedirs(PHOTO_DIR, exist_ok=True)
    raw = http_get_bytes(session, photo_url, referer=f"{BASE_URL}/prografac.php", retries=2, timeout=15)
    if not raw or len(raw) < 400 or b"<html" in raw[:200].lower():
        for ext in [".jpg", ".png", ".jpeg", ".webp"]:
            existing = os.path.join(PHOTO_DIR, fac_code + ext)
            if os.path.exists(existing) and os.path.getsize(existing) > 400:
                return f"images/faculty/{fac_code}{ext}"
        return ""

    # Optimize & normalize orientation into compact JPEG using Pillow when available
    if Image is not None:
        try:
            img = Image.open(io.BytesIO(raw))
            if ImageOps is not None:
                img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                bg.paste(img, mask=img.split()[-1] if "A" in img.mode else None)
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")

            img.thumbnail((360, 360), Image.Resampling.LANCZOS)
            out_path = os.path.join(PHOTO_DIR, f"{fac_code}.jpg")
            img.save(out_path, format="JPEG", quality=86, optimize=True)
            # Clean up any old non-jpg extension if converting from large PNG
            for old_ext in [".png", ".webp", ".jpeg"]:
                old_p = os.path.join(PHOTO_DIR, fac_code + old_ext)
                if os.path.exists(old_p):
                    try:
                        os.remove(old_p)
                    except OSError:
                        pass
            return f"images/faculty/{fac_code}.jpg"
        except Exception:
            pass

    if raw[:8].startswith(b"\x89PNG"):
        ext = ".png"
    elif raw[:3] == b"\xff\xd8\xff":
        ext = ".jpg"
    elif raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        ext = ".webp"
    else:
        ext = ".jpg"

    out_path = os.path.join(PHOTO_DIR, fac_code + ext)
    with open(out_path, "wb") as f:
        f.write(raw)
    return f"images/faculty/{fac_code}{ext}"


def format_degrees_short(qualifications: list) -> str:
    """Extract concise degree summary like 'B.E., M.E., Ph.D.' from official qualification strings."""
    if not qualifications:
        return "Computer Science & Engineering"
    order = []
    seen = set()
    raw_joined = " | ".join(q.get("raw", "") for q in qualifications)
    for label, pattern in [
        ("B.E.", r"\bB\.?\s*E\.?\b"),
        ("B.Tech.", r"\bB\.?\s*Tech\.?\b"),
        ("B.Sc.", r"\bB\.?\s*Sc\.?\b"),
        ("M.E.", r"\bM\.?\s*E\.?\b"),
        ("M.Tech.", r"\bM\.?\s*Tech\.?\b"),
        ("M.S.", r"\bM\.?\s*S\.?\b"),
        ("M.Sc.", r"\bM\.?\s*Sc\.?\b"),
        ("MCA", r"\bM\.?\s*C\.?\s*A\.?\b"),
        ("Ph.D.", r"\bPh\.?\s*D\.?\b"),
    ]:
        if re.search(pattern, raw_joined, re.I) and label not in seen:
            seen.add(label)
            order.append(label)
    if order:
        return ", ".join(order)
    return qualifications[0].get("raw", "Computer Science & Engineering")


def build_yearly_publications(journals, conferences, books, contributions) -> dict:
    counts = {}
    for item in (journals or []) + (conferences or []) + (books or []) + (contributions or []):
        yr = str(item.get("year", "")).strip()
        if yr.isdigit() and 2015 <= int(yr) <= 2030:
            counts[yr] = counts.get(yr, 0) + 1
    return dict(sorted(counts.items()))


def sync_all():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(PHOTO_DIR, exist_ok=True)
    session = create_session()

    print("1. Fetching official CSE faculty table from facultyDetails.php...", flush=True)
    base_list = parse_faculty_details_cse(session)
    print(f"   Found {len(base_list)} CSE faculty records.", flush=True)
    if not base_list:
        raise RuntimeError("Failed to fetch facultyDetails.php CSE list (network or site unavailable).")

    print("2. Initializing CSE department session and reading prografac.php, prg_adm.php, fac_publications.php, projects.php...", flush=True)
    init_cse_session(session)
    faculty_array, stream_map = parse_prografac(session)
    admin_roles = parse_prg_adm(session)
    pub_links = parse_fac_publications_links(session)
    dept_projects = parse_dept_projects(session)

    name_to_fac_id = {}
    for fid, fname in faculty_array.items():
        if str(fid) != "0":
            name_to_fac_id[normalize_name_key(fname)] = str(fid)

    merged_records = []
    photos_downloaded = 0

    for item in base_list:
        nkey = normalize_name_key(item["name"])
        fac_id = name_to_fac_id.get(nkey, "")
        print(f"3. Syncing [{item['sno']:02d}/{len(base_list)}] {item['name']} (fac_id={fac_id or 'N/A'}, code={item['fac_code']})...", flush=True)

        detail = {}
        if fac_id:
            detail = parse_facgen_and_detailed(fac_id, session)

        fac_code = detail.get("fac_code") or item["fac_code"]
        photo_url = f"{BASE_URL}/educms/upload/faculty/{fac_code}" if fac_code else item["photo_source_url"]
        local_photo = download_faculty_photo(photo_url, fac_code, session)
        if local_photo:
            photos_downloaded += 1

        pl = pub_links.get(nkey, {})
        scholar_url = detail.get("scholar_url") or pl.get("scholar_url") or f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(item['name'] + ' PSG College of Technology')}"
        scopus_url = detail.get("scopus_url") or pl.get("scopus_url") or ""
        scopus_id = detail.get("scopus_id") or pl.get("scopus_id") or ""
        orcid_id = pl.get("orcid_id") or ""
        irins_url = pl.get("irins_url") or "https://psgtech.irins.org/"
        linkedin_url = detail.get("linkedin_url") or ""

        raw_projects = detail.get("projects", [])
        for prj in raw_projects:
            ptitle_low = prj["title"].lower()
            for dp in dept_projects:
                if dp["title"].lower() == ptitle_low or ptitle_low[:40] in dp["title"].lower():
                    prj["from"] = dp["from"]
                    prj["to"] = dp["to"]
                    prj["status"] = dp["status"] or prj["status"]
                    if dp["co_pi"] and dp["co_pi"] != "-":
                        prj["co_investigators"] = dp["co_pi"]
                    break

        research_areas = detail.get("research_areas") or detail.get("subject_expertise") or []
        subject_expertise = detail.get("subject_expertise") or []
        specialization = ", ".join(research_areas[:6]) if research_areas else "Computer Science & Engineering"

        journals = detail.get("journals", [])
        conferences = detail.get("conferences", [])
        books = detail.get("books", [])
        contributions = detail.get("contributions", [])
        patents = detail.get("patents", [])
        awards = detail.get("awards", [])
        phd_guidance = detail.get("phd_guidance", [])

        total_pubs = len(journals) + len(conferences) + len(books) + len(contributions)
        doj = detail.get("doj", "")
        exp_str = calc_experience_from_doj(doj, detail.get("academic_experience", []))
        degrees_short = format_degrees_short(detail.get("qualifications", []))
        admin_role = admin_roles.get(nkey, "")
        is_hod = ("head" in item["designation"].lower()) or ("head" in admin_role.lower())

        bio = detail.get("in_brief", "")
        if not bio:
            stream = stream_map.get(nkey, "Department of Computer Science & Engineering")
            doj_part = f" Joined PSG College of Technology on {doj}." if doj else ""
            qual_part = f" Holds {degrees_short}." if degrees_short else ""
            bio = f"{item['name']} serves as {item['designation']} in the {stream}, PSG College of Technology, Coimbatore.{doj_part}{qual_part}"

        record = {
            "id": item["sno"],
            "fac_id": fac_id,
            "fac_code": fac_code,
            "name": item["name"],
            "designation": item["designation"],
            "category": build_category(item["designation"]),
            "isHod": is_hod,
            "admin_role": admin_role,
            "programme_stream": stream_map.get(nkey, "B.E Computer Science and Engineering"),
            "aicteId": item["aicteId"],
            "aicte_id": item["aicteId"],
            "auFin": item["auFin"],
            "au_fin": item["auFin"],
            "date_of_joining": doj,
            "experience": exp_str,
            "email": detail.get("email", ""),
            "degrees": degrees_short,
            "qualifications": detail.get("qualifications", []),
            "photo": local_photo,
            "photo_source_url": photo_url,
            "specialization": specialization,
            "research_areas": research_areas if research_areas else ["Computer Science & Engineering"],
            "subject_expertise": subject_expertise,
            "academic_experience": detail.get("academic_experience", []),
            "memberships": detail.get("memberships", []),
            "bio": bio,
            "publications": total_pubs,
            "journals_count": len(journals),
            "conferences_count": len(conferences),
            "books_count": len(books) + len(contributions),
            "patents_count": len(patents),
            "projects_count": len(raw_projects),
            "awards_count": len(awards),
            "phd_guided_count": len(phd_guidance),
            "programmes_organised_count": detail.get("programmes_organised_count", 0),
            "programmes_attended_count": detail.get("programmes_attended_count", 0),
            "metrics": {
                "publications_count": total_pubs,
                "journals_count": len(journals),
                "conferences_count": len(conferences),
                "books_count": len(books) + len(contributions),
                "patents_count": len(patents),
                "funded_projects_count": len(raw_projects),
                "awards_count": len(awards),
                "phd_guided_count": len(phd_guidance),
            },
            "yearly_publications": build_yearly_publications(journals, conferences, books, contributions),
            "journals": journals,
            "conferences": conferences,
            "books": books,
            "contributions": contributions,
            "patents": patents,
            "projects": raw_projects,
            "awards": awards,
            "phd_guidance": phd_guidance,
            "scholar_url": scholar_url,
            "scopus_url": scopus_url,
            "scopus_id": scopus_id,
            "orcid_id": orcid_id,
            "linkedin_url": linkedin_url,
            "irins_url": irins_url,
            "source_url": f"{BASE_URL}/prografac.php",
        }
        merged_records.append(record)

    with open(FACULTY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(merged_records, f, indent=2, ensure_ascii=False)

    meta = {
        "last_synced_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "last_synced_display": datetime.now().strftime("%d %b %Y"),
        "source": "https://www.psgtech.edu/ (facultyDetails.php, prografac.php, facgen.php, detailed_profile.php, projects.php)",
        "total_faculty": len(merged_records),
        "photos_cached": photos_downloaded,
        "professors_count": sum(1 for r in merged_records if r["category"] == "prof"),
        "associate_professors_count": sum(1 for r in merged_records if r["category"] == "assoc"),
        "assistant_professors_count": sum(1 for r in merged_records if r["category"] == "asst"),
        "total_publications": sum(r["publications"] for r in merged_records),
        "total_patents": sum(r["patents_count"] for r in merged_records),
        "total_projects": sum(r["projects_count"] for r in merged_records),
    }
    with open(SYNC_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print("\n=== SYNC COMPLETE ===", flush=True)
    print(json.dumps(meta, indent=2), flush=True)


if __name__ == "__main__":
    sync_all()
