import re

index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"

with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update top navbar Directory button to call openDirectoryView()
html = html.replace(
    '<button class="hidden md:flex items-center gap-1.5 px-3 py-1.5 border border-outline-variant/70 rounded-lg text-primary text-label-md font-label-md hover:bg-surface-container-low transition-colors duration-150" onclick="showView(\'directory\')">',
    '<button class="hidden md:flex items-center gap-1.5 px-3 py-1.5 border border-outline-variant/70 rounded-lg text-primary text-label-md font-label-md hover:bg-surface-container-low transition-colors duration-150" onclick="openDirectoryView()">'
)

# 2. In showView, add reset for Directory
old_show_view = """      // Update breadcrumb

      const bc = document.getElementById('breadcrumb-current');"""

new_show_view = """      // Reset directory filters if viewing directory
      if (viewId === 'directory') {
        const sInp = document.getElementById('faculty-search-input');
        if (sInp) sInp.value = '';
        if (typeof setFacultyFilter === 'function') {
          setFacultyFilter('all');
        } else if (typeof filterFacultyList === 'function') {
          filterFacultyList();
        }
      }

      // Update breadcrumb

      const bc = document.getElementById('breadcrumb-current');"""

if old_show_view in html and "Reset directory filters if viewing directory" not in html:
    html = html.replace(old_show_view, new_show_view)
    print("Enhanced showView with directory reset")

# 3. Update the modal controller at line 6028+
old_modal_ctrl = """// --- ROBUST MODAL CONTROLLER (USES STYLE.DISPLAY) ---
function openModal(id) {
  const m = document.getElementById(id);
  if (m) {
    m.style.display = 'flex';
    m.classList.remove('hidden');
  }
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) {
    m.style.display = 'none';
    m.classList.add('hidden');
  }
}"""

new_modal_ctrl = """// --- ROBUST MODAL CONTROLLER (USES STYLE.DISPLAY WITH BACKGROUND SCROLL LOCK) ---
function openModal(id) {
  const m = document.getElementById(id);
  if (m) {
    m.style.display = 'flex';
    m.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) {
    m.style.display = 'none';
    m.classList.add('hidden');
    document.body.style.overflow = '';
  }
}"""

if old_modal_ctrl in html:
    html = html.replace(old_modal_ctrl, new_modal_ctrl)
    print("Updated body modal controller with scroll lock")

# 4. Update handlePortalLoginSubmit with validation
old_portal_login = """function handlePortalLoginSubmit() {
  const form = document.getElementById('portal-login-form');
  const view = document.getElementById('portal-logged-in-view');
  const nameEl = document.getElementById('logged-user-name');
  const roleEl = document.getElementById('logged-user-role');
  const avatarEl = document.getElementById('logged-user-avatar');
  const inputId = document.getElementById('portal-user-input');
  const enteredVal = inputId ? inputId.value.trim() : '';

  if (currentLoginTab === 'student') {
    const roll = enteredVal || '23CS101';
    nameEl.textContent = `Student (${roll})`;
    roleEl.textContent = 'Role: B.E. CSE Student • Active Session';
    avatarEl.textContent = (roll.replace(/[^a-zA-Z0-9]/g, '').slice(0, 2) || 'ST').toUpperCase();
  } else {
    const facId = enteredVal || 'FAC-CSE-2657';
    nameEl.textContent = `Faculty Member (${facId})`;
    roleEl.textContent = `Role: Faculty Investigator • AU-FIN: ${facId}`;
    avatarEl.textContent = 'FC';
  }

  if (form) form.classList.add('hidden');
  if (view) view.classList.remove('hidden');

  // Update top header button to show logged-in status IMMEDIATELY
  const topLoginBtn = document.getElementById('top-portal-login-btn');
  if (topLoginBtn) {
    topLoginBtn.innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400"></span><span>Portal Active (SSO)</span>';
    topLoginBtn.className = 'bg-primary text-on-primary px-4 py-1.5 rounded-lg text-label-md font-label-md font-medium hover:bg-primary-container transition-colors duration-150 shadow-sm flex items-center gap-1.5 border-b-2 border-emerald-400';
  }

  showToast('SSO Authentication Successful!');
}"""

new_portal_login = """function handlePortalLoginSubmit() {
  const form = document.getElementById('portal-login-form');
  const view = document.getElementById('portal-logged-in-view');
  const nameEl = document.getElementById('logged-user-name');
  const roleEl = document.getElementById('logged-user-role');
  const avatarEl = document.getElementById('logged-user-avatar');
  const inputId = document.getElementById('portal-user-input');
  const pinInput = document.getElementById('portal-pin-input');
  const errEl = document.getElementById('portal-login-error');

  const enteredVal = inputId ? inputId.value.trim() : '';
  const enteredPin = pinInput ? pinInput.value.trim() : '';

  if (errEl) {
    errEl.classList.add('hidden');
    errEl.textContent = '';
  }

  // Strict Validation: Cannot be empty, and password must be at least 3 characters
  if (!enteredVal) {
    if (errEl) {
      errEl.textContent = currentLoginTab === 'student' ? 'Please enter your Student Roll Number (e.g. 23CS101)' : 'Please enter your Faculty ID / AU-FIN code (e.g. FAC-CSE-2657)';
      errEl.classList.remove('hidden');
    }
    if (inputId) inputId.focus();
    return;
  }

  if (!enteredPin || enteredPin.length < 3) {
    if (errEl) {
      errEl.textContent = 'Please enter a valid password / PIN (minimum 3 characters)';
      errEl.classList.remove('hidden');
    }
    if (pinInput) pinInput.focus();
    return;
  }

  if (currentLoginTab === 'student') {
    const roll = enteredVal;
    nameEl.textContent = `Student (${roll})`;
    roleEl.textContent = 'Role: B.E. CSE Student • Active Session';
    avatarEl.textContent = (roll.replace(/[^a-zA-Z0-9]/g, '').slice(0, 2) || 'ST').toUpperCase();
  } else {
    const facId = enteredVal;
    nameEl.textContent = `Faculty Member (${facId})`;
    roleEl.textContent = `Role: Faculty Investigator • AU-FIN: ${facId}`;
    avatarEl.textContent = 'FC';
  }

  if (form) form.classList.add('hidden');
  if (view) view.classList.remove('hidden');

  // Update top header button to show logged-in status IMMEDIATELY
  const topLoginBtn = document.getElementById('top-portal-login-btn');
  if (topLoginBtn) {
    topLoginBtn.innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400"></span><span>Portal Active (SSO)</span>';
    topLoginBtn.className = 'bg-primary text-on-primary px-4 py-1.5 rounded-lg text-label-md font-label-md font-medium hover:bg-primary-container transition-colors duration-150 shadow-sm flex items-center gap-1.5 border-b-2 border-emerald-400';
  }

  showToast('SSO Authentication Successful!');
}"""

if old_portal_login in html:
    html = html.replace(old_portal_login, new_portal_login)
    print("Updated handlePortalLoginSubmit with validation")

# 5. Append helper functions: openDirectoryView, selectAndShowProfile, selectAndShowDossier, handleAlumniRegisterSubmit, downloadAlumniPassPDF
additional_js = """
// --- DYNAMIC FACULTY PROFILE & DOSSIER VIEW CONTROLLERS ---
window.selectedFacultyId = 1;

window.openDirectoryView = function() {
  const searchInp = document.getElementById('faculty-search-input');
  if (searchInp) searchInp.value = '';
  if (typeof setFacultyFilter === 'function') {
    setFacultyFilter('all');
  } else if (typeof filterFacultyList === 'function') {
    filterFacultyList();
  }
  showView('directory');
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

window.selectAndShowProfile = function(facId) {
  let f = null;
  if (typeof facultyData !== 'undefined' && facultyData.length > 0) {
    const numId = Number(facId);
    if (!isNaN(numId) && numId > 0) {
      f = facultyData.find(x => x.id === numId);
    }
    if (!f && facId) {
      const q = String(facId).toLowerCase().trim();
      f = facultyData.find(x => x.name.toLowerCase().includes(q) || (x.aicteId && x.aicteId.includes(q)) || (x.auFin && String(x.auFin).includes(q)));
    }
    if (!f) f = facultyData[0];
  }
  if (!f) return;

  selectedFacultyId = f.id;

  const nameEl = document.getElementById('profile-hero-name');
  if (nameEl) nameEl.textContent = f.name;

  const desigEl = document.getElementById('profile-hero-desig');
  if (desigEl) desigEl.textContent = `${f.designation} • Department of Computer Science & Engineering`;

  const subEl = document.getElementById('profile-hero-subtitle');
  if (subEl) subEl.textContent = `PSG College of Technology • Anna University Ref: AU-FIN ${f.auFin}`;

  const aicteEl = document.getElementById('profile-meta-aicte');
  if (aicteEl) aicteEl.textContent = `AICTE ID: ${f.aicteId}`;

  const aufinEl = document.getElementById('profile-meta-aufin');
  if (aufinEl) aufinEl.textContent = `AU-FIN: ${f.auFin}`;

  const bioEl = document.getElementById('profile-hero-bio');
  if (bioEl) {
    bioEl.textContent = `${f.name} has over ${f.experience} of distinguished academic, research, and mentoring experience in the Department of Computer Science and Engineering at PSG College of Technology. Scholarly thrusts focus on ${f.specialization}, with over ${f.publications} peer-reviewed publications and ${f.citations}+ academic citations.`;
  }

  const pillsEl = document.getElementById('profile-hero-pills');
  if (pillsEl && f.specialization) {
    pillsEl.innerHTML = f.specialization.split(',').map(s => `<span class="px-2.5 py-1 bg-surface-container-low border border-outline-variant/30 rounded text-label-sm font-label-sm text-primary font-medium">${s.trim()}</span>`).join('');
  }

  const pubsEl = document.getElementById('profile-hero-pubs');
  if (pubsEl) pubsEl.textContent = `${f.publications}+`;

  const citsEl = document.getElementById('profile-hero-cits');
  if (citsEl) citsEl.textContent = `${f.citations}+`;

  showView('profile');
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`Viewing Faculty Profile: ${f.name}`);
};

window.selectAndShowDossier = function(facId) {
  let f = null;
  if (typeof facultyData !== 'undefined' && facultyData.length > 0) {
    const numId = Number(facId);
    if (!isNaN(numId) && numId > 0) {
      f = facultyData.find(x => x.id === numId);
    }
    if (!f && facId) {
      const q = String(facId).toLowerCase().trim();
      f = facultyData.find(x => x.name.toLowerCase().includes(q) || (x.aicteId && x.aicteId.includes(q)) || (x.auFin && String(x.auFin).includes(q)));
    }
    if (!f) f = facultyData[0];
  }
  if (!f) return;

  selectedFacultyId = f.id;

  const dName = document.getElementById('dossier-hero-name');
  if (dName) dName.textContent = f.name;

  const dRole = document.getElementById('dossier-hero-role');
  if (dRole) dRole.textContent = `${f.designation} • ${f.specialization}`;

  const selectEl = document.getElementById('faculty-dossier-select');
  if (selectEl) {
    selectEl.value = f.id;
  }

  showView('dossier');
  window.scrollTo({ top: 0, behavior: 'smooth' });
  showToast(`Viewing Research Dossier: ${f.name}`);
};

window.switchFacultyDossier = function(facId) {
  window.selectAndShowDossier(facId);
};

// --- ALUMNI REGISTRATION & OFFICIAL MEMBERSHIP PASS ---
window.handleAlumniRegisterSubmit = function() {
  const nameInput = document.getElementById('alumni-name-input');
  const batchInput = document.getElementById('alumni-batch-input');
  const name = (nameInput && nameInput.value.trim()) ? nameInput.value.trim() : 'S Narayanan';
  const batch = (batchInput && batchInput.value.trim()) ? batchInput.value.trim() : 'B.E. CSE 2024';
  const passId = 'PSG-ALUMNI-2025-' + Math.floor(1000 + Math.random() * 9000);

  const confirmedNameEl = document.getElementById('alumni-confirmed-name');
  if (confirmedNameEl) confirmedNameEl.textContent = `${name} (${batch})`;

  const passIdEl = document.getElementById('alumni-pass-id-label');
  if (passIdEl) passIdEl.textContent = 'Membership ID: ' + passId;

  const infoView = document.getElementById('alumni-info-view');
  const confirmedView = document.getElementById('alumni-confirmed-view');
  if (infoView) infoView.classList.add('hidden');
  if (confirmedView) confirmedView.classList.remove('hidden');

  showToast(`Alumni registration confirmed for ${name}!`);
};

window.downloadAlumniPassPDF = function() {
  if (window.jspdf && window.jspdf.jsPDF) {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();
    const confirmedNameEl = document.getElementById('alumni-confirmed-name');
    const name = (confirmedNameEl && confirmedNameEl.textContent) ? confirmedNameEl.textContent : 'S Narayanan (B.E. CSE 2024)';
    const passIdEl = document.getElementById('alumni-pass-id-label');
    const passId = (passIdEl && passIdEl.textContent) ? passIdEl.textContent : 'Membership ID: PSG-ALUMNI-2025-5821';

    doc.setFillColor(0, 23, 55);
    doc.rect(10, 10, 190, 34, 'F');
    doc.setTextColor(255, 255, 255);
    doc.setFontSize(15);
    doc.setFont('helvetica', 'bold');
    doc.text('PSG COLLEGE OF TECHNOLOGY, COIMBATORE', 105, 22, { align: 'center' });
    doc.setFontSize(9);
    doc.setFont('helvetica', 'normal');
    doc.text('Department of CSE • Global Alumni Association & Industry Network', 105, 30, { align: 'center' });
    doc.text('ESTABLISHED 1951 • AUTONOMOUS INSTITUTION AFFILIATED TO ANNA UNIVERSITY', 105, 36, { align: 'center' });

    doc.setTextColor(15, 23, 42);
    doc.setFontSize(13);
    doc.setFont('helvetica', 'bold');
    doc.text('OFFICIAL CSE ALUMNI LIFETIME MEMBERSHIP PASS', 20, 58);

    doc.setFontSize(10);
    doc.setFont('helvetica', 'normal');
    doc.text(`Alumnus:            ${name}`, 20, 72);
    doc.text(`${passId}`, 20, 82);
    doc.text('Membership Status:  VERIFIED LIFETIME ALUMNUS', 20, 92);
    doc.text('Active Chapters:    Silicon Valley, Bengaluru, Singapore & Chennai Chapters', 20, 102);
    doc.text('Privileges:         Quadrangle Reunion Access, Hackathon Mentorship & Digital Hub ID', 20, 112);
    doc.text(`Issued On:          ${new Date().toLocaleDateString('en-GB')}`, 20, 122);

    doc.setDrawColor(218, 165, 32);
    doc.setLineWidth(1);
    doc.rect(15, 62, 180, 70);

    doc.setFontSize(8);
    doc.setTextColor(100, 116, 139);
    doc.text('PSG Tech CSE Alumni Network — Peelamedu, Coimbatore 641004. Verified Institutional Credential.', 105, 142, { align: 'center' });

    doc.save('PSG_Tech_CSE_Alumni_Pass.pdf');
    showToast('Downloaded Official Alumni Pass (PDF)!');
  } else {
    showToast('Alumni Pass confirmed: PSG-ALUMNI-2025');
  }
};

// Auto-close modal when clicking outside modal dialog & lock background
window.addEventListener('click', (e) => {
  if (e.target.id && e.target.id.endsWith('-modal') && !e.target.classList.contains('hidden')) {
    closeModal(e.target.id);
  }
});

// Initialize Dossier Select options dynamically on load
window.addEventListener('DOMContentLoaded', () => {
  const sel = document.getElementById('faculty-dossier-select');
  if (sel && typeof facultyData !== 'undefined') {
    sel.innerHTML = facultyData.map(f => `<option value="${f.id}">${f.name} (${f.designation})</option>`).join('');
  }
});
"""

if "selectAndShowProfile" not in html:
    html = html.replace('function handleResearchContactSubmit() {', additional_js + '\nfunction handleResearchContactSubmit() {')
    print("Injected dynamic faculty and alumni functions")

# 6. Update open3DFlipBookModal and close3DFlipBookModal
old_flip_code = """function open3DFlipBookModal(facId) {
  const f = facultyData.find(x => x.id === (facId || selectedFacultyId)) || facultyData[0];
  currentBookFaculty = f;
  currentBookPage = 1;
  const titleEl = document.getElementById('modal-book-title');
  if (titleEl) titleEl.textContent = `${f.name} — Interactive Digital Dossier`;
  renderFlipBookPage();
  const m = document.getElementById('flip-book-modal');
  if (m) {
    m.style.display = 'flex';
    m.classList.remove('hidden');
  }
}

function close3DFlipBookModal() {
  const m = document.getElementById('flip-book-modal');
  if (m) {
    m.style.display = 'none';
    m.classList.add('hidden');
  }
}"""

new_flip_code = """function open3DFlipBookModal(facId) {
  const targetId = Number(facId || selectedFacultyId);
  const f = (typeof facultyData !== 'undefined' ? facultyData.find(x => x.id === targetId) : null) || (typeof facultyData !== 'undefined' ? facultyData[0] : null);
  if (!f) return;
  currentBookFaculty = f;
  currentBookPage = 1;
  const titleEl = document.getElementById('modal-book-title');
  if (titleEl) titleEl.textContent = `${f.name} — Interactive Digital Dossier`;
  renderFlipBookPage();
  const m = document.getElementById('flip-book-modal');
  if (m) {
    m.style.display = 'flex';
    m.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }
}

function close3DFlipBookModal() {
  const m = document.getElementById('flip-book-modal');
  if (m) {
    m.style.display = 'none';
    m.classList.add('hidden');
    document.body.style.overflow = '';
  }
}"""

if old_flip_code in html:
    html = html.replace(old_flip_code, new_flip_code)
    print("Updated 3D Flip-Book modal with scroll lock and safe ID lookup")

# 7. Update downloadOfficialCVPDF to handle string / number IDs
old_cv_lookup = "const f = facultyData.find(x => x.id === facId) || facultyData[0];"
new_cv_lookup = "const targetId = Number(facId || selectedFacultyId); const f = (typeof facultyData !== 'undefined' ? facultyData.find(x => x.id === targetId) : null) || (typeof facultyData !== 'undefined' ? facultyData[0] : null);"

if old_cv_lookup in html:
    html = html.replace(old_cv_lookup, new_cv_lookup)
    print("Updated downloadOfficialCVPDF with safe ID lookup")

# 8. Ensure all modal containers have overflow-y-auto
modal_ids = [
    'flip-book-modal', 'alumni-modal', 'contact-research-modal',
    'research-integrity-modal', 'grievance-modal', 'portal-login-modal',
    'admissions-modal', 'symposium-modal', 'virtual-tour-modal',
    'campus-visit-modal', 'remote-proxy-modal', 'nirf-modal'
]

for m_id in modal_ids:
    pattern = f'id="{m_id}" class="([^"]*)"'
    match = re.search(pattern, html)
    if match:
        classes = match.group(1)
        if 'overflow-y-auto' not in classes:
            new_classes = classes + ' overflow-y-auto'
            html = html.replace(f'id="{m_id}" class="{classes}"', f'id="{m_id}" class="{new_classes}"')
            print(f"Added overflow-y-auto to {m_id}")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("All features and fixes successfully applied to index.html!")
