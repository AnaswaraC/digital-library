import re

index_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html"

with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Fix line 687 in view-home (remove accidental id="dossier-publications-list")
html = html.replace(
    '<div class="space-y-4" id="dossier-publications-list">\n\n<div class="inline-flex items-center gap-2 px-3 py-1 bg-surface-container-high',
    '<div class="space-y-4">\n\n<div class="inline-flex items-center gap-2 px-3 py-1 bg-surface-container-high'
)

# 2. Add id="dossier-publications-list" to Publications Items in view-dossier
html = html.replace(
    '<!-- Publications Items -->\n\n<div class="space-y-4">\n\n<div data-pubtype="journals"',
    '<!-- Publications Items -->\n\n<div class="space-y-4" id="dossier-publications-list">\n\n<div data-pubtype="journals"'
)

# 3. Add Vision & Mission and Announcements into view-home
home_addons = """
<!-- ========================================================================= -->
<!-- FORMAL DEPARTMENT VISION & MISSION BENTO -->
<!-- ========================================================================= -->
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
</div>

<!-- ========================================================================= -->
<!-- LIVE DEPARTMENT ANNOUNCEMENTS & ACTIVITIES FEED -->
<!-- ========================================================================= -->
<div class="bg-surface-container-lowest p-6 rounded-xl border border-outline-variant/40 shadow-sm space-y-4">
  <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-outline-variant/30 pb-3">
    <div class="flex items-center gap-2">
      <span class="material-symbols-outlined text-secondary text-2xl">campaign</span>
      <div>
        <h3 class="text-title-lg font-title-lg text-primary font-bold">Department Announcements &amp; Flagship Events</h3>
        <p class="text-body-sm font-body-sm text-outline">Academic Year 2024–2025 Live Notice Board</p>
      </div>
    </div>
    <button onclick="openModal('symposium-modal')" class="px-3 py-1.5 bg-primary text-white text-label-sm font-label-sm rounded-lg hover:bg-primary-container transition-colors flex items-center gap-1 shadow-sm shrink-0">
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
      <p class="text-body-sm text-on-surface-variant line-clamp-2">Flagship biennial conference bringing together global researchers in Artificial Intelligence, Quantum Computing, and Distributed Systems.</p>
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
</div>
"""

home_target = '<div class="bg-surface-container p-6 rounded-xl border border-outline-variant/40 flex flex-col md:flex-row items-center justify-between gap-6">'
if 'Department Vision &amp; Mission' not in html:
    html = html.replace(home_target, home_addons + '\n\n' + home_target)
    print("Injected Vision & Mission and Announcements into view-home!")

# 4. Remove comment markers /* and */ that disabled script controllers
html = html.replace('// Old controller replaced\n/*', '// Production controllers active')
html = html.replace('\n*/\n</script>', '\n</script>')

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("Applied critical fixes successfully to index.html!")
