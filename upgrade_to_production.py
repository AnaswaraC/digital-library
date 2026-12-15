import json
import re

index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"
faculty_json_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\faculty.json"
activities_json_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\activities.json"
library_json_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\library.json"

with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

with open(faculty_json_path, 'r', encoding='utf-8') as f:
    faculty_data_json = json.load(f)

# 1. REMOVE WORK MODE BADGE & METADATA
html = re.sub(r'<meta name="ai-work-mode"[^>]*>', '', html)
html = re.sub(r'<meta name="llms-txt"[^>]*>', '', html)
html = re.sub(r'<link rel="alternate" type="text/plain" href="/llms.txt"[^>]*>', '', html)
html = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', '', html)

old_badge_block = """<div class="flex items-center gap-2">
        <a href="/work-mode.html" target="_blank" class="text-label-sm font-label-sm bg-emerald-50 hover:bg-emerald-100 text-emerald-800 px-3 py-1 rounded-full border border-emerald-300 hidden sm:flex items-center gap-1.5 transition-colors shadow-sm font-semibold" title="View Machine-Readable AI Work Mode & Architecture Specification">
          <span class="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
          <span>Work Mode: Active ↗</span>
        </a>

        <div class="text-label-sm font-label-sm bg-surface-container px-3 py-1 rounded-full text-primary border border-outline-variant/40 hidden sm:flex items-center gap-1.5">

<span class="w-2 h-2 rounded-full bg-emerald-600 animate-pulse"></span>

          Academic Year 2024–2025 Live

        </div>
      </div>"""

clean_badge_block = """<div class="text-label-sm font-label-sm bg-surface-container px-3 py-1 rounded-full text-primary border border-outline-variant/40 hidden sm:flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-emerald-600 animate-pulse"></span>
          Academic Year 2024–2025 Live
        </div>"""

if old_badge_block in html:
    html = html.replace(old_badge_block, clean_badge_block)
    print("Removed Work Mode badge from top sub-bar")

# 2. SCREEN 1: FIX FACULTY STAT (48+ -> 35 Distinguished Faculty)
html = html.replace(
    '<p class="text-display-lg-mobile font-headline-md text-primary font-bold">48+</p>\n\n<p class="text-body-sm font-body-sm text-on-surface-variant mt-1">Full-time Faculty Members (85% holding Ph.D. degrees from premiere institutes)</p>',
    '<p class="text-display-lg-mobile font-headline-md text-primary font-bold">35</p>\n\n<p class="text-body-sm font-body-sm text-on-surface-variant mt-1">Distinguished Faculty Members (Professors, Associate &amp; Assistant Professors)</p>'
)

# 3. SCREEN 1: ADD FORMAL VISION & MISSION BENTO CARD
vision_mission_html = """<!-- Vision & Mission Bento Card -->
<div class="bg-surface-container-lowest p-6 rounded-xl border border-outline-variant/40 shadow-sm space-y-4">
  <div class="flex items-center gap-2 border-b border-outline-variant/30 pb-3">
    <span class="material-symbols-outlined text-secondary text-2xl">flag</span>
    <div>
      <h3 class="text-title-lg font-title-lg text-primary font-bold">Department Vision &amp; Mission</h3>
      <p class="text-body-sm font-body-sm text-outline">Autonomous Regulations • NBA Tier-1 Accredited Academic Framework</p>
    </div>
  </div>
  <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-body-sm font-body-sm">
    <div class="p-4 bg-surface-container-low rounded-lg border-l-4 border-secondary space-y-1.5">
      <h4 class="font-bold text-primary flex items-center gap-1.5 text-title-md">
        <span class="material-symbols-outlined text-secondary text-[20px]">visibility</span>
        Department Vision
      </h4>
      <p class="text-on-surface-variant leading-relaxed">
        To be a premier center of excellence in Computer Science and Engineering education, scientific inquiry, and technological innovation, preparing globally competitive graduates with strong ethical values to lead the digital transformation of society.
      </p>
    </div>
    <div class="p-4 bg-surface-container-low rounded-lg border-l-4 border-primary space-y-1.5">
      <h4 class="font-bold text-primary flex items-center gap-1.5 text-title-md">
        <span class="material-symbols-outlined text-primary text-[20px]">rocket_launch</span>
        Department Mission
      </h4>
      <ul class="text-on-surface-variant space-y-1.5 list-disc list-inside leading-relaxed">
        <li>Provide rigorous foundational and applied computing education aligned with evolving global industry thrusts.</li>
        <li>Foster high-impact interdisciplinary research, patenting, and translational tech in AI, Cloud, and Systems.</li>
        <li>Cultivate ethical leadership, sustainable engineering problem-solving, and entrepreneurial mindsets.</li>
      </ul>
    </div>
  </div>
</div>"""

if 'Department Vision &amp; Mission' not in html:
    html = html.replace('<!-- Milestone Heritage Timeline -->', vision_mission_html + '\n\n<!-- Milestone Heritage Timeline -->')
    print("Added formal Vision & Mission section to Screen 1")

# 4. SCREEN 1: ADD LIVE DEPARTMENT ANNOUNCEMENTS & ACTIVITIES FEED
announcements_html = """<!-- Live Department Announcements & Flagship Events Feed -->
<div class="bg-surface-container-lowest p-6 rounded-xl border border-outline-variant/40 shadow-sm space-y-4">
  <div class="flex items-center justify-between border-b border-outline-variant/30 pb-3">
    <div class="flex items-center gap-2">
      <span class="material-symbols-outlined text-secondary text-2xl">campaign</span>
      <div>
        <h3 class="text-title-lg font-title-lg text-primary font-bold">Department Announcements &amp; Upcoming Events</h3>
        <p class="text-body-sm font-body-sm text-outline">Academic Year 2024–2025 Live Notice Board</p>
      </div>
    </div>
    <button onclick="openModal('symposium-modal')" class="px-3 py-1.5 bg-primary text-white text-label-sm font-label-sm rounded-lg hover:bg-primary-container transition-colors flex items-center gap-1 shadow-sm">
      <span class="material-symbols-outlined text-[16px]">how_to_reg</span>
      <span>Register for Events</span>
    </button>
  </div>
  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
    <div class="p-4 bg-surface-container-low rounded-lg border border-outline-variant/30 space-y-2">
      <div class="flex items-center justify-between">
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-secondary-fixed text-on-secondary-fixed uppercase">Conference</span>
        <span class="text-label-sm text-outline font-medium">Dec 18–20, 2026</span>
      </div>
      <h4 class="font-bold text-primary text-title-md">ICACIS 2026 — Int'l Conference on Advanced Computing</h4>
      <p class="text-body-sm text-on-surface-variant line-clamp-2">Biennial flagship research conference bringing together global researchers in AI, Quantum Computing, and Distributed Systems.</p>
      <div class="flex items-center justify-between pt-1 text-label-sm">
        <span class="text-outline">Venue: F-Block Auditorium</span>
        <button onclick="openModal('symposium-modal')" class="text-primary font-bold hover:underline">Register ↗</button>
      </div>
    </div>
    <div class="p-4 bg-surface-container-low rounded-lg border border-outline-variant/30 space-y-2">
      <div class="flex items-center justify-between">
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-primary/10 text-primary uppercase">Workshop</span>
        <span class="text-label-sm text-outline font-medium">Nov 28–29, 2026</span>
      </div>
      <h4 class="font-bold text-primary text-title-md">National Workshop on LLM Engineering &amp; Agentic AI</h4>
      <p class="text-body-sm text-on-surface-variant line-clamp-2">Hands-on technical workshop on building RAG pipelines, fine-tuning open-weights models, and deploying multi-agent swarms.</p>
      <div class="flex items-center justify-between pt-1 text-label-sm">
        <span class="text-outline">Venue: CSE Research Lab (E-302)</span>
        <button onclick="openModal('symposium-modal')" class="text-primary font-bold hover:underline">Register ↗</button>
      </div>
    </div>
  </div>
</div>"""

if 'Department Announcements &amp; Upcoming Events' not in html:
    html = html.replace('<!-- Academic Programs Bento Grid -->', announcements_html + '\n\n<!-- Academic Programs Bento Grid -->')
    print("Added live Announcements & Activities feed to Screen 1")

# 5. SCREEN 2: ADD RESEARCH AREA DROPDOWN FILTER & AU-FIN SEARCH
old_filter_tabs = """<button class="filter-tab px-3 py-1.5 text-label-sm font-label-sm rounded-lg font-medium text-on-surface hover:bg-surface-container-high transition-colors" id="filter-tab-asst" onclick="setFacultyFilter('asst')">

Assistant Professors (26)

</button>

</div>"""

new_filter_tabs = """<button class="filter-tab px-3 py-1.5 text-label-sm font-label-sm rounded-lg font-medium text-on-surface hover:bg-surface-container-high transition-colors" id="filter-tab-asst" onclick="setFacultyFilter('asst')">
Assistant Professors (26)
</button>
</div>

<div class="flex items-center gap-2">
  <label for="faculty-research-filter" class="text-label-sm font-label-sm text-outline hidden sm:block">Specialization:</label>
  <select id="faculty-research-filter" onchange="filterFacultyList()" class="bg-surface-container-lowest border border-outline-variant rounded-lg px-3 py-1.5 text-body-sm font-body-sm text-primary focus:outline-none focus:border-primary">
    <option value="all">All Research Thrusts (35)</option>
    <option value="intelligence">Artificial Intelligence &amp; NLP</option>
    <option value="cloud">Cloud Computing &amp; HPC Systems</option>
    <option value="security">Cyber Security &amp; Cryptography</option>
    <option value="data">Data Science &amp; Knowledge Graphs</option>
    <option value="vision">Computer Vision &amp; Deep Learning</option>
    <option value="software">Software Engineering &amp; IoT</option>
  </select>
</div>"""

if old_filter_tabs in html:
    html = html.replace(old_filter_tabs, new_filter_tabs)
    print("Added Research Area dropdown filter to Screen 2")

# 6. SCREEN 3: ADD ID MARKERS TO ALL PROFILE BENTO SECTIONS
html = html.replace(
    '<div class="space-y-3">\n\n<div class="p-3 bg-surface-container-low rounded-lg border-l-2 border-secondary">',
    '<div id="profile-qualifications-container" class="space-y-3">\n<div class="p-3 bg-surface-container-low rounded-lg border-l-2 border-secondary">'
)

html = html.replace(
    '<div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-body-sm font-body-sm">\n\n<div class="p-3 bg-surface-container-low rounded-lg">\n\n<strong class="text-primary block">Cloud Computing Architecture</strong>',
    '<div id="profile-teaching-container" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-body-sm font-body-sm">\n<div class="p-3 bg-surface-container-low rounded-lg">\n<strong class="text-primary block">Cloud Computing Architecture</strong>'
)

html = html.replace(
    '<ul class="space-y-2.5 text-body-sm font-body-sm text-on-surface-variant">\n\n<li class="flex items-start gap-2">\n\n<span class="material-symbols-outlined text-secondary text-[18px] mt-0.5">check_circle</span>\n\n<span><strong>Head of the Department (i/c):</strong>',
    '<ul id="profile-governance-container" class="space-y-2.5 text-body-sm font-body-sm text-on-surface-variant">\n<li class="flex items-start gap-2">\n<span class="material-symbols-outlined text-secondary text-[18px] mt-0.5">check_circle</span>\n<span><strong>Head of the Department (i/c):</strong>'
)

html = html.replace(
    '<div class="absolute bottom-0 inset-x-0 bg-primary/90 text-on-primary text-[10px] text-center py-0.5 font-semibold">\n\n                  HOD (i/c)\n\n                </div>',
    '<div id="profile-hero-hod-badge" class="absolute bottom-0 inset-x-0 bg-primary/90 text-on-primary text-[10px] text-center py-0.5 font-semibold">\n                  HOD (i/c)\n                </div>'
)

html = html.replace(
    '<span class="px-3 py-1 bg-secondary-fixed text-on-secondary-fixed rounded-full text-label-sm font-label-sm font-semibold border border-secondary/30">\n\n                Professor &amp; Head (i/c)\n\n              </span>',
    '<span id="profile-hero-desig-badge" class="px-3 py-1 bg-secondary-fixed text-on-secondary-fixed rounded-full text-label-sm font-label-sm font-semibold border border-secondary/30">\n                Professor &amp; Head (i/c)\n              </span>'
)

html = html.replace(
    '<span class="text-display-lg-mobile font-headline-md text-primary font-bold">31</span>',
    '<span id="profile-hero-hindex" class="text-display-lg-mobile font-headline-md text-primary font-bold">31</span>'
)

html = html.replace(
    '<span class="text-display-lg-mobile font-headline-md text-secondary font-bold">₹2.10 Cr</span>',
    '<span id="profile-hero-grants" class="text-display-lg-mobile font-headline-md text-secondary font-bold">₹2.10 Cr</span>'
)

# 7. SCREEN 5: DOSSIER DYNAMIC PUBLICATIONS CONTAINER
old_dossier_cards = """<div class="space-y-4" id="dossier-publications-list">"""
if old_dossier_cards not in html:
    # Find dossier publications section
    html = html.replace(
        '<div class="space-y-4">',
        '<div class="space-y-4" id="dossier-publications-list">',
        1
    )

# 8. ADMISSIONS MODAL: ADD REAL ENQUIRY FORM FIELDS
old_adm_form = """    <!-- Admissions Initial View -->
    <div id="adm-form-body" class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-950">
        <strong>Anna University Single Window / TANCET / GATE:</strong> All admissions to B.E. CSE, M.E. CSE, and Ph.D. are strictly merit-based in compliance with Tamil Nadu state government and AICTE guidelines.
      </div>
      <div class="space-y-2">
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">B.E. Computer Science and Engineering (4 Years)</div>
          <div class="text-slate-600 mt-0.5">Eligibility: Higher Secondary (+2) with Mathematics, Physics, Chemistry. Single Window Counselling (TNEA). Intake: 180 seats.</div>
        </div>
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">M.E. Computer Science and Engineering (2 Years)</div>
          <div class="text-slate-600 mt-0.5">Eligibility: B.E./B.Tech. in CSE/IT or equivalent. TANCET / GATE qualification. Intake: 25 seats.</div>
        </div>
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">Doctoral Programme (Ph.D. in Computing)</div>
          <div class="text-slate-600 mt-0.5">Recognized Research Centre of Anna University. 35 Approved Research Supervisors.</div>
        </div>
      </div>
      <div class="flex gap-2 pt-2">
        <button onclick="downloadAdmissionsBrochurePDF()" class="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold rounded-lg transition-colors flex items-center justify-center gap-1">
          <span class="material-symbols-outlined text-[14px]">picture_as_pdf</span>
          <span>Download Brochure (PDF)</span>
        </button>
        <button onclick="handleAdmissionsSubmit()" class="flex-1 py-2.5 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors shadow-sm">
          Submit Online Enquiry
        </button>
      </div>
    </div>"""

new_adm_form = """    <!-- Admissions Initial View with Real Form Fields -->
    <div id="adm-form-body" class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-950">
        <strong>Anna University Single Window / TANCET / GATE:</strong> All admissions to B.E. CSE, M.E. CSE, and Ph.D. are strictly merit-based in compliance with Tamil Nadu state government and AICTE guidelines.
      </div>
      
      <div class="space-y-2.5 pt-1">
        <div id="adm-error-banner" class="hidden p-2 bg-red-50 border border-red-200 text-red-700 text-[11px] rounded font-semibold"></div>
        <div>
          <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Applicant Full Name *</label>
          <input type="text" id="adm-name" placeholder="e.g. S Narayanan" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
        </div>
        <div class="grid grid-cols-2 gap-2">
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Email Address *</label>
            <input type="email" id="adm-email" placeholder="e.g. candidate@gmail.com" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
          </div>
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Program of Interest *</label>
            <select id="adm-program" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
              <option value="B.E. Computer Science and Engineering">B.E. CSE (4 Years / TNEA)</option>
              <option value="M.E. Computer Science and Engineering">M.E. CSE (2 Years / TANCET/GATE)</option>
              <option value="Ph.D. in Computer Science & Engineering">Ph.D. in Computing (Anna University)</option>
            </select>
          </div>
        </div>
        <div>
          <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Academic Background / Entrance Score</label>
          <input type="text" id="adm-score" placeholder="e.g. HSC +2 Cutoff 196.5 / GATE CS Score 680" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
        </div>
        <div>
          <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Specific Query / Inquiry Message</label>
          <textarea id="adm-query" rows="2" placeholder="Ask about curriculum, seat availability, research laboratories..." class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none"></textarea>
        </div>
      </div>

      <div class="flex gap-2 pt-2">
        <button onclick="downloadAdmissionsBrochurePDF()" class="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold rounded-lg transition-colors flex items-center justify-center gap-1">
          <span class="material-symbols-outlined text-[14px]">picture_as_pdf</span>
          <span>Download Brochure (PDF)</span>
        </button>
        <button onclick="handleAdmissionsSubmit()" class="flex-1 py-2.5 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors shadow-sm">
          Submit Online Enquiry
        </button>
      </div>
    </div>"""

if old_adm_form in html:
    html = html.replace(old_adm_form, new_adm_form)
    print("Added real form fields to Admissions Modal")

# 9. SYMPOSIUM MODAL: ADD REAL DELEGATE REGISTRATION FIELDS
old_symp_form = """    <!-- Symposium Initial View -->
    <div id="symp-form-body" class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-4 bg-blue-50/70 rounded-xl border border-blue-200 space-y-1">
        <h4 class="font-bold text-sm text-blue-950">INFOCREST 2025 &amp; HackPSG Flagship Technical Fest</h4>
        <p class="text-blue-900 text-xs">Organized by Computer Science and Engineering Association (CSEA) in collaboration with IEEE Student Branch (October 17–19, 2025).</p>
      </div>
      <div class="space-y-2">
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200 flex items-center justify-between">
          <div>
            <div class="font-bold text-slate-900">HackPSG: 24-Hour National Hackathon</div>
            <div class="text-slate-600 mt-0.5">Theme: Generative AI, Decentralized Edge &amp; Smart Mobility. Prize pool: ₹2,00,000.</div>
          </div>
          <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 shrink-0">Upcoming</span>
        </div>
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200 flex items-center justify-between">
          <div>
            <div class="font-bold text-slate-900">ICACIS: Int'l Conference on Advanced Computing</div>
            <div class="text-slate-600 mt-0.5">IEEE Technical Co-Sponsorship &amp; Scopus Proceedings Indexing.</div>
          </div>
          <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800 shrink-0">Dec 2025</span>
        </div>
      </div>
      <button onclick="handleEventRegisterSubmit()" class="w-full py-2.5 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors shadow-sm">
        Register for Event Notifications &amp; Pass
      </button>
    </div>"""

new_symp_form = """    <!-- Symposium Initial View with Real Delegate Fields -->
    <div id="symp-form-body" class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-4 bg-blue-50/70 rounded-xl border border-blue-200 space-y-1">
        <h4 class="font-bold text-sm text-blue-950">INFOCREST 2026 &amp; HackPSG Flagship Technical Fest</h4>
        <p class="text-blue-900 text-xs">Organized by Computer Science and Engineering Association (CSEA) in collaboration with IEEE Student Branch.</p>
      </div>
      
      <div class="space-y-2.5 pt-1">
        <div id="symp-error-banner" class="hidden p-2 bg-red-50 border border-red-200 text-red-700 text-[11px] rounded font-semibold"></div>
        <div>
          <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Delegate Full Name *</label>
          <input type="text" id="symp-name" placeholder="e.g. S Narayanan" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
        </div>
        <div class="grid grid-cols-2 gap-2">
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">College / Organization *</label>
            <input type="text" id="symp-org" placeholder="e.g. PSG College of Technology" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
          </div>
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Delegate Category *</label>
            <select id="symp-category" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
              <option value="Student Delegate">Student Delegate</option>
              <option value="Faculty / Research Scholar">Faculty / Research Scholar</option>
              <option value="Industry Delegate">Industry Professional</option>
            </select>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-2">
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Email Address *</label>
            <input type="email" id="symp-email" placeholder="e.g. delegate@psgtech.ac.in" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
          </div>
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Target Event Track *</label>
            <select id="symp-track" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
              <option value="HackPSG 24-Hour National Hackathon">HackPSG: 24-Hour Hackathon</option>
              <option value="ICACIS Research Paper Track">ICACIS: Technical Paper Track</option>
              <option value="Generative AI & LLM Hands-on Workshop">Hands-on AI/LLM Workshop</option>
            </select>
          </div>
        </div>
      </div>

      <button onclick="handleEventRegisterSubmit()" class="w-full py-2.5 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors shadow-sm">
        Register for Event Notifications &amp; Pass
      </button>
    </div>"""

if old_symp_form in html:
    html = html.replace(old_symp_form, new_symp_form)
    print("Added real form fields to Symposium Modal")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("HTML structure upgraded successfully!")
