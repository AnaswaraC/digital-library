import re

index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"

with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update window.openModal and window.closeModal to lock background scrolling
old_modal_engine = """  <!-- Global Robust Modal & PDF Engine in <head> -->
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
    };"""

new_modal_engine = """  <!-- Global Robust Modal & PDF Engine in <head> -->
  <script>
    window.openModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.remove('hidden');
      m.style.setProperty('display', 'flex', 'important');
      document.body.style.overflow = 'hidden';
    };
    window.closeModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.add('hidden');
      m.style.setProperty('display', 'none', 'important');
      document.body.style.overflow = '';
    };"""

if old_modal_engine in html:
    html = html.replace(old_modal_engine, new_modal_engine)
    print("Updated openModal and closeModal with background scroll lock")
else:
    print("Notice: old_modal_engine pattern not exact, updating via regex")
    html = re.sub(
        r'window\.openModal = function\(id\) \{[\s\S]*?m\.style\.setProperty\(\'display\', \'flex\', \'important\'\);[\s\S]*?\};',
        """window.openModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.remove('hidden');
      m.style.setProperty('display', 'flex', 'important');
      document.body.style.overflow = 'hidden';
    };""",
        html
    )
    html = re.sub(
        r'window\.closeModal = function\(id\) \{[\s\S]*?m\.style\.setProperty\(\'display\', \'none\', \'important\'\);[\s\S]*?\};',
        """window.closeModal = function(id) {
      var m = document.getElementById(id);
      if (!m) return;
      m.classList.add('hidden');
      m.style.setProperty('display', 'none', 'important');
      document.body.style.overflow = '';
    };""",
        html
    )

# 2. Add ID markers to profile hero elements so selectAndShowProfile can populate them
html = html.replace(
    '<h1 class="text-headline-lg font-headline-lg text-primary tracking-tight">Dr. KARPAGAM G R</h1>',
    '<h1 id="profile-hero-name" class="text-headline-lg font-headline-lg text-primary tracking-tight">Dr. KARPAGAM G R</h1>'
)
html = html.replace(
    '<p class="text-title-lg font-title-lg text-secondary font-semibold mt-0.5">\n\n                  Professor and Head of Department (i/c) • Department of Computer Science &amp; Engineering\n\n                </p>',
    '<p id="profile-hero-desig" class="text-title-lg font-title-lg text-secondary font-semibold mt-0.5">\n                  Professor and Head of Department (i/c) • Department of Computer Science &amp; Engineering\n                </p>'
)
html = html.replace(
    '<p class="text-body-sm font-body-sm text-outline mt-1">\n\n                  PSG College of Technology • Anna University Recognized Research Supervisor (Ref: 2657121975)\n\n                </p>',
    '<p id="profile-hero-subtitle" class="text-body-sm font-body-sm text-outline mt-1">\n                  PSG College of Technology • Anna University Recognized Research Supervisor (Ref: 2657121975)\n                </p>'
)
html = html.replace(
    '<p class="text-body-md font-body-md text-on-surface-variant leading-relaxed">',
    '<p id="profile-hero-bio" class="text-body-md font-body-md text-on-surface-variant leading-relaxed">'
)
html = html.replace(
    '<div class="flex flex-wrap gap-2 pt-2">',
    '<div id="profile-hero-pills" class="flex flex-wrap gap-2 pt-2">'
)
html = html.replace(
    '<span class="text-display-lg-mobile font-headline-md text-primary font-bold">148+</span>',
    '<span id="profile-hero-pubs" class="text-display-lg-mobile font-headline-md text-primary font-bold">148+</span>'
)
html = html.replace(
    '<span class="text-display-lg-mobile font-headline-md text-secondary font-bold">3,840+</span>',
    '<span id="profile-hero-cits" class="text-display-lg-mobile font-headline-md text-secondary font-bold">3,840+</span>'
)

# 3. Add ID markers to dossier hero elements
html = html.replace(
    'Investigator: <strong>Dr. KARPAGAM G R</strong>, Professor &amp; Head (i/c) • Department of CSE',
    'Investigator: <strong id="dossier-hero-name">Dr. KARPAGAM G R</strong>, <span id="dossier-hero-role">Professor &amp; Head (i/c) • Department of CSE</span>'
)

# 4. Enhance Alumni Modal with interactive registration and confirmation screen
old_alumni_body = """    <div class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-950">
        <strong>Over 6,200 CSE Alumni Across 42 Countries:</strong> Leading AI research laboratories, founding successful tech startups, and directing Fortune 500 engineering teams.
      </div>
      <div class="space-y-2">
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">Alumni Mentorship &amp; Placement Support</div>
          <div class="text-slate-600 mt-0.5">Active mentorship chapters in Silicon Valley, Bengaluru, Singapore, London, and Chennai conducting mock technical interviews and seed grant evaluations.</div>
        </div>
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">Annual Alumni Homecoming: December 2025</div>
          <div class="text-slate-600 mt-0.5">Grand reunion and Industry-Academia panel in the PSG Tech Quadrangle.</div>
        </div>
      </div>
      <div class="flex gap-2 pt-2">
        <a href="https://alumni.psgtech.ac.in" target="_blank" class="flex-1 py-2.5 bg-primary text-white font-bold rounded-lg text-center hover:bg-primary-container transition-colors">
          Visit Official Alumni Portal ↗
        </a>
        <button onclick="closeModal('alumni-modal'); showToast('Registered for Alumni updates!');" class="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold rounded-lg transition-colors">
          Join Alumni Network
        </button>
      </div>
    </div>"""

new_alumni_body = """    <!-- Alumni Initial Info View -->
    <div id="alumni-info-view" class="p-6 space-y-4 text-xs text-slate-700">
      <div class="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-950">
        <strong>Over 6,200 CSE Alumni Across 42 Countries:</strong> Leading AI research laboratories, founding successful tech startups, and directing Fortune 500 engineering teams.
      </div>
      <div class="space-y-2">
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">Alumni Mentorship &amp; Placement Support</div>
          <div class="text-slate-600 mt-0.5">Active mentorship chapters in Silicon Valley, Bengaluru, Singapore, London, and Chennai conducting mock technical interviews and seed grant evaluations.</div>
        </div>
        <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
          <div class="font-bold text-slate-900">Annual Alumni Homecoming: December 2025</div>
          <div class="text-slate-600 mt-0.5">Grand reunion and Industry-Academia panel in the PSG Tech Quadrangle.</div>
        </div>
      </div>

      <div class="space-y-2 pt-1 border-t border-slate-200">
        <div>
          <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Your Full Name</label>
          <input type="text" id="alumni-name-input" placeholder="e.g. S Narayanan" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
        </div>
        <div class="grid grid-cols-2 gap-2">
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Graduating Batch / Degree</label>
            <input type="text" id="alumni-batch-input" placeholder="e.g. B.E. CSE 2024" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
          </div>
          <div>
            <label class="block font-bold text-slate-700 uppercase text-[10px] mb-1">Current Organization / Role</label>
            <input type="text" id="alumni-role-input" placeholder="e.g. Software Engineer" class="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-primary focus:outline-none">
          </div>
        </div>
      </div>

      <div class="flex gap-2 pt-2">
        <a href="https://alumni.psgtech.ac.in" target="_blank" class="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold rounded-lg text-center transition-colors">
          Visit Official Alumni Portal ↗
        </a>
        <button onclick="handleAlumniRegisterSubmit()" class="flex-1 py-2.5 bg-primary text-white font-bold rounded-lg hover:bg-primary-container transition-colors shadow-sm">
          Join Alumni Network
        </button>
      </div>
    </div>

    <!-- Alumni Confirmed View -->
    <div id="alumni-confirmed-view" class="p-6 space-y-4 text-xs text-center hidden">
      <div class="w-12 h-12 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center mx-auto text-2xl font-bold">✓</div>
      <div>
        <h4 class="font-bold text-sm text-slate-900">Alumni Registration Confirmed!</h4>
        <p class="text-slate-600 text-[11px] mt-1" id="alumni-pass-id-label">Membership ID: PSG-ALUMNI-2025-5821</p>
      </div>
      <div class="p-3 bg-emerald-50 rounded-lg border border-emerald-200 text-left text-[11px] space-y-1 text-emerald-950">
        <div><strong>Member:</strong> <span id="alumni-confirmed-name">S Narayanan</span></div>
        <div><strong>Status:</strong> Verified Lifetime CSE Alumnus (Active Network Member)</div>
        <div><strong>Network Directory:</strong> Enrolled in Silicon Valley, Bengaluru &amp; Chennai Chapters</div>
        <div><strong>Privileges:</strong> Mentorship access, alumni homecoming tickets &amp; research updates</div>
      </div>
      <div class="flex gap-2">
        <button onclick="downloadAlumniPassPDF()" class="flex-1 py-2.5 bg-emerald-700 hover:bg-emerald-800 text-white font-bold rounded-lg transition-colors flex items-center justify-center gap-1">
          <span class="material-symbols-outlined text-[14px]">picture_as_pdf</span>
          <span>Download Membership Pass (PDF)</span>
        </button>
        <button onclick="closeModal('alumni-modal')" class="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-lg transition-colors">Close</button>
      </div>
    </div>"""

if old_alumni_body in html:
    html = html.replace(old_alumni_body, new_alumni_body)
    print("Updated Alumni Modal with verified interactive confirmation screen")

# 5. Add portal login error element to login form
old_login_fields = """      <div class="space-y-3 pt-2">
        <div>
          <label id="portal-label-id" class="block text-[11px] font-bold text-slate-700 uppercase mb-1">Roll Number (Student)</label>"""

new_login_fields = """      <div class="space-y-3 pt-2">
        <div id="portal-login-error" class="hidden p-2.5 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg font-medium flex items-center gap-1.5"></div>
        <div>
          <label id="portal-label-id" class="block text-[11px] font-bold text-slate-700 uppercase mb-1">Roll Number (Student)</label>"""

if old_login_fields in html:
    html = html.replace(old_login_fields, new_login_fields)
    print("Added portal login error banner")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("HTML structural updates completed successfully!")
