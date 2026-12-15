# PSG College of Technology — Department of Computer Science & Engineering
## Digital Knowledge Hub & Scholarly Repository (Production Release 2026)

[![Institution](https://img.shields.io/badge/PSG%20Tech-Autonomous%20Anna%20University-001737.svg)](https://www.psgtech.edu)
[![Department](https://img.shields.io/badge/Department-Computer%20Science%20%26%20Engineering-002d62.svg)](https://www.psgtech.edu)
[![Academic Year](https://img.shields.io/badge/Academic%20Year-2025--2026%20%2F%202026--2027-fdd588.svg)](https://www.psgtech.edu)
[![Accreditation](https://img.shields.io/badge/NBA-Tier--1%20(6%20Years)-emerald.svg)](https://www.psgtech.edu)
[![NAAC](https://img.shields.io/badge/NAAC-Grade%20A%2B%2B%20(3.68%20CGPA)-amber.svg)](https://www.psgtech.edu)

---

### Project Overview
The **PSG Tech CSE Digital Knowledge Hub** is an institutional digital ecosystem that unifies scholarly publications, faculty dossiers, curriculum regulations, and department resources into a single high-performance Single Page Application (SPA). Designed with 1:1 fidelity to institutional guidelines, it showcases the department's academic heritage and research excellence.

- **Developer:** **Narayanan S** (`Naren2309`, `narayanansubbiah23@gmail.com`)
- **Faculty Mentor & Advisor:** **Mr. Roopak C M**, Assistant Professor (AU-FIN: `2666781996`, AICTE ID: `1-422722650`)
- **Head of Department (i/c):** **Dr. G. R. Karpagam**, Professor & Head (i/c)

---

### Key Architectural Modules & Views
1. **Department Overview & Heritage (`#home`):**
   - Formal Department Vision and 3-point Mission bento grid.
   - Interactive research clusters (Deep Learning, Cloud & HPC, Cryptography & Networks).
   - Real-time Department Announcements & Flagship Events feed (`data/activities.json`).
   - Daily Pioneer Quotation engine (Turing, Hopper, Ritchie).

2. **Faculty Directory (`#directory`):**
   - 35 full-time distinguished faculty members with real-time multi-attribute search (Name, Designation, Specialization, AICTE ID, AU-FIN).
   - Category filtering (All, Professors, Associate Professors, Assistant Professors) and research area filtering.
   - Responsive 8-card pagination.

3. **Individual Faculty Profile (`#profile`):**
   - 100% dynamic rendering for all 35 faculty members.
   - Genuine degrees, AICTE ID, AU-FIN, grants, teaching portfolio, and verified identifiers (Google Scholar, IRINS, Scopus, ORCID).
   - Strict conditional governance: HOD badge rendered exclusively for Dr. G. R. Karpagam; faculty advisor designation for Mr. Roopak C M.

4. **3D Interactive Digital Flip-Book (`#flip` / Modal):**
   - 4-page interactive digital dossier with realistic page-turn animation and keyboard arrow navigation.
   - Page 1: Academic Overview & Scopus Metrics.
   - Page 2: Peer-Reviewed Transactions & Conferences.
   - Page 3: Sponsored Extramural Grants & Patents.
   - Page 4: Honors, Awards, and Verified Institutional Identifiers.

5. **Scholarly Research Dossier (`#dossier`):**
   - Comprehensive faculty publication matrix with live filtering across Journals, Conferences, and Patents.
   - One-click dynamic BibTeX citation generation.
   - Direct links to Google Scholar, IRINS, and publisher DOIs.

6. **Digital Library & Central Repositories (`#library`):**
   - Instant search across B.E. & M.E. courses, textbooks, and open preprints.
   - Real-time filtering across Undergraduate Core, PG Specializations, and Research Centers.

7. **Department Research Analytics (`#analytics`):**
   - Total indexed research output: **1,495+ Publications** (890 Journals + 485 Conferences + 82 Book Chapters + 38 Patents).
   - Yearly scholarly growth trajectories and citation impact metrics.

---

### Fully Validated Institutional Modals
All 12 interactive dialogs feature complete form validation, accessible ARIA dialog roles (`role="dialog"`, `aria-modal="true"`), background scroll lock, and Escape key dismissal:
1. **Institutional Portal Access (`portal-login-modal`):**
   - Label: Institutional Portal Demo & Scholar Access.
   - Quick one-click test credentials:
     * Student: `23CS101` / `demo123`
     * Faculty: `FAC-CSE-2657` / `demo123`
   - Strict credential verification; updates top navbar to authenticated state.
2. **Admissions Gateway (2026–2027) (`admissions-modal`):**
   - Online enquiry form for B.E., M.E., and Ph.D. programmes with valid email verification.
   - Official 2026–2027 Admissions Information Brochure (PDF).
   - Autonomous Curriculum & Regulations 2024–2026 (PDF).
3. **Global Alumni Association (`alumni-modal`):**
   - Registration form requiring full name, graduating batch, role, and email.
   - Official vector Alumni Network Membership Card (PDF).
4. **Campus Visiting Guide & Gate Pass (`campus-visit-modal`):**
   - Requisition pass requiring full visitor details and official institution.
   - Vector Visitor Requisition Pass (PDF).
5. **National Symposium & Events (2026) (`symposium-modal`):**
   - Synchronized schedule for INFOCREST 2026 (Sept 25–26), HackPSG 2026 (Oct 9–10), and ICACIS 2026 (Dec 18–20).
   - Vector Delegate Pass (PDF).
6. **Research Coordination Office (`contact-research-modal`) & Grievance Redressal (`grievance-modal`).**

---

### Running the Application Locally

#### Method 1: Using the Included Python Backend Server (Recommended)
This ZIP includes a zero-dependency Python backend `server.py` that handles both static file serving and REST API endpoints:
```bash
# Navigate to the extracted folder
cd psg-cse-digital-hub

# Start the server (default port 5173)
python server.py

# Open your browser at:
# http://localhost:5173
```

#### Method 2: Any Standard HTTP Server
```bash
python -m http.server 5173
# Or via Node.js:
# npx serve . -p 5173
```

---

### Live Institutional Cloudflare Link
- **Live URL:** `https://seeks-catalogs-mix-outdoors.trycloudflare.com`

---
*Autonomous Institution Affiliated to Anna University • Peelamedu, Coimbatore 641004*
