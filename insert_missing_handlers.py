index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"

with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

target = """function handleResearchContactSubmit() {
  closeModal('contact-research-modal');
  showToast('Research inquiry dispatched to Department Research Coordinator');
}"""

replacement = """// --- ALUMNI REGISTRATION & OFFICIAL MEMBERSHIP PASS ---
function handleAlumniRegisterSubmit() {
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
}
window.handleAlumniRegisterSubmit = handleAlumniRegisterSubmit;

function downloadAlumniPassPDF() {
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
}
window.downloadAlumniPassPDF = downloadAlumniPassPDF;

// --- DYNAMIC FACULTY PROFILE & DOSSIER VIEW CONTROLLERS ---
let selectedFacultyId = 1;
window.selectedFacultyId = selectedFacultyId;

function openDirectoryView() {
  const searchInp = document.getElementById('faculty-search-input');
  if (searchInp) searchInp.value = '';
  if (typeof setFacultyFilter === 'function') {
    setFacultyFilter('all');
  } else if (typeof filterFacultyList === 'function') {
    filterFacultyList();
  }
  showView('directory');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
window.openDirectoryView = openDirectoryView;

function selectAndShowProfile(facId) {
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
  window.selectedFacultyId = f.id;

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
}
window.selectAndShowProfile = selectAndShowProfile;

function selectAndShowDossier(facId) {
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
  window.selectedFacultyId = f.id;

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
}
window.selectAndShowDossier = selectAndShowDossier;

function switchFacultyDossier(facId) {
  selectAndShowDossier(facId);
}
window.switchFacultyDossier = switchFacultyDossier;

function handleResearchContactSubmit() {
  closeModal('contact-research-modal');
  showToast('Research inquiry dispatched to Department Research Coordinator');
}
window.handleResearchContactSubmit = handleResearchContactSubmit;"""

if target in html:
    html = html.replace(target, replacement)
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("SUCCESS: Injected all missing functions into index.html!")
else:
    print("ERROR: Target string not found in index.html!")
