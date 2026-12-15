import re, json

index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"
faculty_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\faculty.json"
activities_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\activities.json"

# 1. Update faculty.json irins_url to active live portal
with open(faculty_path, 'r', encoding='utf-8') as f:
    facs = json.load(f)
for fac in facs:
    fac['irins_url'] = "https://irins.inflibnet.ac.in/"
with open(faculty_path, 'w', encoding='utf-8') as f:
    json.dump(facs, f, indent=2)
print("Updated faculty.json with live IRINS portal URLs")

# 2. Update activities.json registration links to in-app modal
with open(activities_path, 'r', encoding='utf-8') as f:
    acts = json.load(f)
for act in acts:
    act['registration_link'] = "javascript:openModal('symposium-modal')"
    if 'report_link' in act:
        act['report_link'] = "javascript:openModal('symposium-modal')"
with open(activities_path, 'w', encoding='utf-8') as f:
    json.dump(acts, f, indent=2)
print("Updated activities.json with in-app modal registration links")

# 3. Update index.html
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

# A. Add global openModal / closeModal in <head>
head_script = """  <!-- Global Robust Modal & PDF Engine in <head> -->
  <script>
    window.openModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.remove('hidden');
      m.style.setProperty('display', 'flex', 'important');
    };
    window.closeModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.add('hidden');
      m.style.setProperty('display', 'none', 'important');
    };
  </script>
</head>"""

if 'window.openModal =' not in html[:html.find('</head>')]:
    html = html.replace('</head>', head_script, 1)

# B. Add top-portal-login-btn ID to Portal Login header button
html = re.sub(
    r'<button\s+class="([^"]*)"\s+onclick="openModal\(\'portal-login-modal\'\)"',
    r'<button id="top-portal-login-btn" class="\1" onclick="openModal(\'portal-login-modal\')"',
    html,
    count=1
)

# C. Fix syntax error in script 9 line 6106
syntax_bug = "const topLoginBtn = document.querySelector('button[onclick=\\\"openModal('portal-login-modal')\\\"]');"
syntax_fix = "const topLoginBtn = document.getElementById('top-portal-login-btn');"
if syntax_bug in html:
    html = html.replace(syntax_bug, syntax_fix)
else:
    # Also search for any querySelector variant
    html = re.sub(
        r'const topLoginBtn = document\.querySelector\([^)]+\);',
        'const topLoginBtn = document.getElementById("top-portal-login-btn");',
        html
    )

# D. Remove dangling duplicate HTML at lines 5663-5669
dangling_pattern = """      <div class="pt-2 flex gap-3">
        <button onclick="downloadRegulations()" class="flex-1 py-2 bg-slate-100 hover:bg-slate-200 font-bold rounded-lg text-slate-800 transition-colors">Download Brochure (.txt)</button>
        <button onclick="closeModal('admissions-modal'); showToast('Admissions enquiry logged with Dean Admissions Office');" class="flex-1 py-2 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors">Submit Online Enquiry</button>
      </div>
    </div>
  </div>
</div>"""
if dangling_pattern in html:
    html = html.replace(dangling_pattern, '')
    print("Removed dangling duplicate HTML")

# E. Ensure visitor name and org in campus-visit-modal default to Narayanan S
html = html.replace(
    'id="visitor-name" placeholder="e.g. S Narayanan"',
    'id="visitor-name" value="Narayanan S" placeholder="e.g. Narayanan S"'
)
html = html.replace(
    'id="visitor-org" placeholder="e.g. PSG College of Technology / External Institute"',
    'id="visitor-org" value="PSG College of Technology" placeholder="e.g. PSG College of Technology"'
)

# F. Replace any leftover downloadRegulations() with downloadRegulationsPDF()
html = html.replace('onclick="downloadRegulations()"', 'onclick="downloadRegulationsPDF()"')
html = html.replace('onclick="generateGatePass()"', 'onclick="generateGatePassPDF()"')

# G. Replace any Brochure (.txt) with Brochure (PDF)
html = html.replace('Download Brochure (.txt)', 'Download Brochure (PDF)')
html = html.replace('Download Regulations (.txt)', 'Download Regulations (PDF)')

# H. Fix all modals style="display: none;" -> ensure openModal handles flex display
# Also make sure all modals have class z-[9999]
for mid in ['portal-login-modal', 'admissions-modal', 'symposium-modal', 'virtual-tour-modal', 
            'campus-visit-modal', 'remote-proxy-modal', 'nirf-modal', 'alumni-modal', 
            'contact-research-modal', 'research-integrity-modal', 'grievance-modal', 'flip-book-modal']:
    html = re.sub(
        r'<div id="' + mid + r'" class="([^"]*)"([^>]*)>',
        lambda m: f'<div id="{mid}" class="fixed inset-0 z-[9999] bg-slate-950/80 backdrop-blur-sm hidden flex items-center justify-center p-4" style="display: none;">',
        html
    )

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("index.html fully updated!")
