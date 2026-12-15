// PSG CSE Digital Knowledge Hub - 1:1 Google Stitch Matching Layout Engine

function renderStitchShell(activePage = 'home') {
  const container = document.getElementById('stitch-app-shell');
  if (!container) return;

  const currentContent = container.innerHTML;

  container.innerHTML = `
    <!-- Top Bar (Exact Stitch Header) -->
    <header class="bg-white border-b border-slate-200 sticky top-0 z-40">
      <div class="w-full px-6 py-2.5 flex items-center justify-between gap-4">
        
        <!-- Left: Branding -->
        <div class="flex items-center gap-3">
          <!-- Dark square logo badge with 'P' matching Stitch -->
          <div class="w-9 h-9 rounded-lg bg-slate-900 text-white flex items-center justify-center font-serif font-black text-lg shadow-sm shrink-0">
            P
          </div>
          <div class="leading-tight">
            <div class="text-xs font-extrabold text-slate-900 tracking-tight flex items-center gap-1.5">
              <span>PSG College of Technology — CSE</span>
              <span class="w-1.5 h-1.5 rounded-full bg-slate-400"></span>
            </div>
            <div class="text-[10px] text-slate-500 font-medium">Department of Computer Science & Engineering</div>
          </div>

          <!-- Top Navigation Links -->
          <nav class="hidden xl:flex items-center gap-6 ml-8 text-xs font-medium text-slate-600">
            <a href="https://www.psgtech.edu" target="_blank" class="hover:text-slate-900 transition-colors">Admissions</a>
            <a href="activities.html" class="hover:text-slate-900 transition-colors">Symposium</a>
            <a href="activities.html" class="hover:text-slate-900 transition-colors">Conferences</a>
            <a href="https://www.psgtech.edu" target="_blank" class="hover:text-slate-900 transition-colors">Alumni</a>
          </nav>
        </div>

        <!-- Center / Right Controls -->
        <div class="flex items-center gap-3">
          <!-- Search Input -->
          <div class="relative w-64 lg:w-80">
            <svg class="w-4 h-4 text-slate-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
            <input type="text" onkeyup="handleGlobalHeaderSearch(event)" placeholder="Search faculty, papers..." class="w-full pl-9 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600 focus:bg-white transition-all text-slate-700">
          </div>

          <!-- Directory Quick Link -->
          <a href="directory.html" class="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors">
            <span>📁 Directory</span>
          </a>

          <!-- Portal Login Button (Stitch 1:1) -->
          <button onclick="toggleAiAssistant()" class="inline-flex items-center gap-1.5 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs px-3.5 py-1.5 rounded-lg shadow-sm transition-all">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"/></svg>
            <span>Portal Login</span>
          </button>
        </div>

      </div>
    </header>

    <!-- Main Outer Wrapper: Left Sidebar + Desktop Canvas -->
    <div class="flex-grow flex w-full">
      
      <!-- STITCH 1:1 LIGHT SIDEBAR -->
      <aside class="w-64 bg-white border-r border-slate-200 shrink-0 flex flex-col justify-between p-4 sticky top-[57px] h-[calc(100vh-57px)] overflow-y-auto">
        
        <div>
          <!-- Sidebar Header Badge -->
          <div class="flex items-start gap-2.5 pb-4 border-b border-slate-100 mb-4">
            <div class="w-8 h-8 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 flex items-center justify-center text-base shrink-0">
              🎓
            </div>
            <div>
              <div class="text-xs font-bold text-slate-900 leading-none">Department of CSE</div>
              <div class="text-[10px] font-semibold text-amber-800 mt-0.5">Excellence in Computing</div>
              <div class="inline-block mt-1 px-1.5 py-0.5 rounded text-[9px] font-extrabold bg-slate-100 text-slate-500 uppercase tracking-wider">
                EST. 1987 • AUTONOMOUS
              </div>
            </div>
          </div>

          <!-- Navigation Links (Stitch Order & Icons) -->
          <nav class="space-y-1 text-xs font-medium text-slate-700">
            <a href="index.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'home' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">🏠</span>
              <span>Department Home</span>
            </a>
            
            <a href="directory.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'directory' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">👥</span>
              <span>Faculty Directory</span>
            </a>

            <a href="flip.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'flip' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">👤</span>
              <span>Faculty Profile (3D)</span>
            </a>

            <a href="research.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'research' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">📑</span>
              <span>Research Dossier</span>
            </a>

            <a href="analytics.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'analytics' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">🔬</span>
              <span>Department Research</span>
            </a>

            <a href="library.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'library' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">📚</span>
              <span>Digital Library</span>
            </a>

            <a href="activities.html" class="flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${activePage === 'activities' ? 'bg-blue-50 text-blue-900 font-bold border-l-4 border-blue-900' : 'hover:bg-slate-50 text-slate-600 hover:text-slate-900'}">
              <span class="text-sm">🌐</span>
              <span>Open Resources</span>
            </a>
          </nav>
        </div>

        <!-- Sidebar Bottom: Accreditation & Campus -->
        <div class="pt-4 border-t border-slate-100 space-y-3">
          <!-- Accreditation Standing Box (Stitch 1:1) -->
          <div class="p-3 rounded-xl bg-amber-50/70 border border-amber-200/80 text-[10px] space-y-1">
            <div class="text-amber-950 font-bold flex items-center gap-1">
              <span>🛡️</span>
              <span>Accreditation Standing</span>
            </div>
            <div class="text-slate-700 leading-snug">
              <strong>NBA Tier-1 (Washington Accord) Accredited</strong> & <strong>NAAC A++ Institutional Grade</strong>
            </div>
            <div class="text-slate-500 text-[9px] pt-1 border-t border-amber-200/50">
              Permanent Affiliation: Anna University
            </div>
          </div>

          <!-- Peelamedu Campus Box -->
          <div class="text-[10px] text-slate-500 space-y-1">
            <div class="flex items-center gap-1 font-semibold text-slate-700">
              <span>📍</span>
              <span>Peelamedu Campus</span>
            </div>
            <div>Coimbatore - 641 004, TN, India</div>
          </div>

          <a href="https://www.psgtech.edu" target="_blank" class="w-full block text-center py-1.5 bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 rounded-lg text-xs font-semibold transition-colors shadow-sm">
            Campus Visiting Guide
          </a>
        </div>

      </aside>

      <!-- MAIN PAGE CONTENT OUTLET -->
      <main class="flex-grow min-w-0 bg-[#f8fafc] p-6 lg:p-8">
        ${currentContent}
      </main>

    </div>
  `;
}

function handleGlobalHeaderSearch(e) {
  if (e.key === 'Enter') {
    const q = e.target.value.trim();
    if (q) {
      window.location.href = `directory.html?search=${encodeURIComponent(q)}`;
    }
  }
}
