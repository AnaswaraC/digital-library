with open(r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html", "r", encoding="utf-8") as f:
    html = f.read()

checks = [
    'window.openModal = function',
    'window.closeModal = function',
    'function setLoginTab',
    'function handlePortalLoginSubmit',
    'function handlePortalLogout',
    'function handleEventRegisterSubmit',
    'function handleAdmissionsSubmit',
    'function generateGatePassPDF',
    'function downloadOfficialCVPDF',
    'function downloadRegulationsPDF',
    'function downloadEventPassPDF',
    'function open3DFlipBookModal'
]

print("=== CHECKING FUNCTIONS ===")
for fn in checks:
    status = 'OK' if fn in html else 'FAIL'
    print(f"[{status}] {fn}")

modals = [
    'admissions-modal',
    'symposium-modal',
    'alumni-modal',
    'portal-login-modal',
    'campus-visit-modal',
    'contact-research-modal',
    'research-integrity-modal',
    'grievance-modal',
    'virtual-tour-modal',
    'nirf-modal',
    'flip-book-modal'
]

print("\n=== CHECKING MODALS ===")
for m in modals:
    needle = f'id="{m}"'
    status = 'OK' if needle in html else 'FAIL'
    print(f"[{status}] {needle}")

print("\n=== CHECKING NO BROKEN .txt LABELS ===")
print("Contains 'Brochure (.txt)':", "Brochure (.txt)" in html)
print("Contains 'GatePass_${passId}.txt':", "GatePass_${passId}.txt" in html)
print("Contains 'Regulations_2024.txt':", "Regulations_2024.txt" in html)
