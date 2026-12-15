// PSG CSE Digital Knowledge Hub - AI Library Assistant (Text-Based)

let aiFaculty = [];
let aiCourses = [];

// Fetch index data
fetch('data/faculty.json?v=' + Date.now(), { cache: 'no-store' }).then(r => r.json()).then(d => aiFaculty = d).catch(() => {});
fetch('data/library.json').then(r => r.json()).then(d => aiCourses = d.courses || []).catch(() => {});

// Inject Assistant HTML into body
document.addEventListener('DOMContentLoaded', () => {
  const assistantEl = document.createElement('div');
  assistantEl.id = 'psg-ai-assistant';
  assistantEl.innerHTML = `
    <!-- Floating Trigger Button -->
    <div class="fixed bottom-6 right-6 z-50">
      <button id="ai-trigger-btn" onclick="toggleAiAssistant()" class="flex items-center gap-2 bg-gradient-to-r from-amber-500 to-amber-400 hover:from-amber-400 hover:to-amber-300 text-slate-950 font-bold px-4 py-3 rounded-full shadow-2xl transition-all transform hover:scale-105 border-2 border-amber-300 group">
        <span class="text-xl">🤖</span>
        <span class="text-xs tracking-wide">AI Library Assistant</span>
        <span class="flex h-2.5 w-2.5 relative">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-slate-950 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-slate-900"></span>
        </span>
      </button>
    </div>

    <!-- Assistant Chat Drawer / Modal -->
    <div id="ai-drawer" class="fixed inset-y-0 right-0 w-full sm:w-96 bg-white shadow-2xl z-50 transform translate-x-full transition-transform duration-300 flex flex-col border-l border-slate-300">
      
      <!-- Drawer Header -->
      <div class="p-4 bg-gradient-to-r from-blue-950 to-indigo-950 text-white flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-9 h-9 rounded-full bg-amber-400 text-slate-950 flex items-center justify-center font-bold text-lg">
            🤖
          </div>
          <div>
            <h4 class="font-bold text-sm font-serif">PSG CSE AI Assistant</h4>
            <p class="text-[10px] text-amber-300">Digital Library & Faculty Intelligence</p>
          </div>
        </div>
        <button onclick="toggleAiAssistant()" class="text-slate-300 hover:text-white text-lg font-bold p-1">
          ✕
        </button>
      </div>

      <!-- Suggestion Chips Bar -->
      <div class="p-2.5 bg-slate-100 border-b border-slate-200 flex items-center gap-1.5 overflow-x-auto text-[11px] whitespace-nowrap">
        <span class="text-slate-500 font-semibold text-[10px]">Quick:</span>
        <button onclick="askAssistant('Find Mr. Roopak C M')" class="px-2 py-1 bg-white hover:bg-blue-50 text-blue-900 rounded border border-slate-300 font-medium">Mr. Roopak C M</button>
        <button onclick="askAssistant('GATE CS preparation')" class="px-2 py-1 bg-white hover:bg-blue-50 text-blue-900 rounded border border-slate-300 font-medium">GATE Exam</button>
        <button onclick="askAssistant('Who works on Cloud Computing?')" class="px-2 py-1 bg-white hover:bg-blue-50 text-blue-900 rounded border border-slate-300 font-medium">Cloud Faculty</button>
        <button onclick="askAssistant('Data Structures syllabus')" class="px-2 py-1 bg-white hover:bg-blue-50 text-blue-900 rounded border border-slate-300 font-medium">Data Structures</button>
      </div>

      <!-- Messages Stream -->
      <div id="ai-messages" class="flex-grow p-4 overflow-y-auto space-y-3 text-xs bg-slate-50">
        <!-- Initial Welcome Message -->
        <div class="flex items-start gap-2">
          <div class="w-6 h-6 rounded-full bg-blue-950 text-amber-400 text-xs flex items-center justify-center shrink-0">🤖</div>
          <div class="bg-white p-3 rounded-xl rounded-tl-none border border-slate-200 shadow-sm text-slate-700 leading-relaxed max-w-[85%]">
            Hello! I am your <strong>PSG CSE Digital Library Assistant</strong>. How can I help you today?
            <ul class="mt-2 list-disc pl-4 space-y-1 text-[11px] text-slate-500">
              <li>Discover faculty members & open their 3D flip-books</li>
              <li>Find course notes, question papers & syllabus</li>
              <li>Search research publications and conference venues</li>
              <li>Access competitive exam portals (GATE, GRE)</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Input Bar -->
      <div class="p-3 bg-white border-t border-slate-200">
        <form onsubmit="handleAssistantSubmit(event)" class="flex gap-2">
          <input type="text" id="ai-input" placeholder="Ask about faculty, papers, courses, GATE..." class="flex-grow px-3 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600">
          <button type="submit" class="bg-blue-900 hover:bg-blue-800 text-white font-bold px-3 py-2 rounded-lg text-xs transition-colors">
            Ask
          </button>
        </form>
        <div class="mt-2 text-[10px] text-slate-400 text-center">
          Instant Client-Side Intelligence • Zero API Cost • 100% Offline
        </div>
      </div>

    </div>
  `;
  document.body.appendChild(assistantEl);
});

let isAiOpen = false;

function toggleAiAssistant() {
  const drawer = document.getElementById('ai-drawer');
  if (!drawer) return;
  isAiOpen = !isAiOpen;
  if (isAiOpen) {
    drawer.classList.remove('translate-x-full');
    document.getElementById('ai-input')?.focus();
  } else {
    drawer.classList.add('translate-x-full');
  }
}

function askAssistant(query) {
  const input = document.getElementById('ai-input');
  if (input) {
    input.value = query;
    processAssistantQuery(query);
  }
}

function handleAssistantSubmit(e) {
  e.preventDefault();
  const input = document.getElementById('ai-input');
  const query = input.value.trim();
  if (!query) return;
  input.value = '';
  processAssistantQuery(query);
}

function appendUserMessage(text) {
  const messages = document.getElementById('ai-messages');
  const div = document.createElement('div');
  div.className = 'flex items-start justify-end gap-2';
  div.innerHTML = `
    <div class="bg-blue-900 text-white p-3 rounded-xl rounded-tr-none shadow-sm max-w-[85%] leading-relaxed">
      ${text}
    </div>
  `;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

function appendBotMessage(html) {
  const messages = document.getElementById('ai-messages');
  const div = document.createElement('div');
  div.className = 'flex items-start gap-2';
  div.innerHTML = `
    <div class="w-6 h-6 rounded-full bg-blue-950 text-amber-400 text-xs flex items-center justify-center shrink-0">🤖</div>
    <div class="bg-white p-3 rounded-xl rounded-tl-none border border-slate-200 shadow-sm text-slate-800 leading-relaxed max-w-[85%]">
      ${html}
    </div>
  `;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

function processAssistantQuery(query) {
  appendUserMessage(query);
  const q = query.toLowerCase();

  // 1. Specific Roopak Sir search
  if (q.includes('roopak') || q.includes('cmr')) {
    const f = aiFaculty.find(fac => fac.id === 27) || {
      id: 27,
      title: "Mr. ROOPAK C M",
      designation: "Assistant Professor",
      research_areas: ["Artificial Intelligence", "NLP", "Digital Libraries"],
      email: "cmr.cse@psgtech.ac.in"
    };

    setTimeout(() => {
      appendBotMessage(`
        <div>
          <div class="font-bold text-blue-950 text-sm mb-1">${f.name}</div>
          <div class="text-[11px] text-amber-800 font-semibold mb-1">${f.designation}</div>
          <div class="text-[11px] text-slate-600 mb-2">Research Focus: ${f.research_areas.join(', ')}</div>
          <div class="p-2 bg-blue-50 rounded border border-blue-200 mb-2">
            📧 <a href="mailto:${f.email}" class="text-blue-700 underline">${f.email}</a>
          </div>
          <a href="flip.html?id=${f.id}" class="inline-flex items-center gap-1 bg-amber-400 hover:bg-amber-300 text-slate-950 font-bold px-3 py-1.5 rounded text-[11px]">
            <span>📖 Open Mr. Roopak's 3D Flip-Book</span> →
          </a>
        </div>
      `);
    }, 300);
    return;
  }

  // 2. Head of Department
  if (q.includes('hod') || q.includes('head') || q.includes('karpagam')) {
    const f = aiFaculty.find(fac => fac.id === 1);
    setTimeout(() => {
      appendBotMessage(`
        <div>
          <div class="font-bold text-blue-950 text-sm mb-1">${f ? f.title : 'Dr. G. R. Karpagam'}</div>
          <div class="text-[11px] text-amber-800 font-semibold mb-1">Professor & Head (i/c), Dept of CSE</div>
          <p class="text-[11px] text-slate-600 mb-2">Specializing in Cloud Computing, Software Architecture, and Distributed Systems with 26+ years experience.</p>
          <a href="flip.html?id=1" class="inline-flex items-center gap-1 bg-blue-900 hover:bg-blue-800 text-white font-bold px-3 py-1.5 rounded text-[11px]">
            <span>📖 Open Dr. Karpagam's Flip-Book</span> →
          </a>
        </div>
      `);
    }, 300);
    return;
  }

  // 3. Competitive Exams / GATE
  if (q.includes('gate') || q.includes('exam') || q.includes('tancet') || q.includes('gre')) {
    setTimeout(() => {
      appendBotMessage(`
        <div>
          <div class="font-bold text-slate-900 mb-1">🎯 Competitive Exam Portals:</div>
          <ul class="space-y-1.5 text-[11px]">
            <li>• <a href="https://gate2025.iitr.ac.in/" target="_blank" class="text-blue-700 font-semibold underline">GATE CS/IT 2025 Official Portal</a></li>
            <li>• <a href="https://tancet.annauniv.edu/" target="_blank" class="text-blue-700 font-semibold underline">TANCET / CEETA-PG Entrance</a></li>
            <li>• <a href="https://ugcnet.nta.ac.in/" target="_blank" class="text-blue-700 font-semibold underline">UGC-NET / CSIR JRF</a></li>
            <li>• <a href="https://leetcode.com/" target="_blank" class="text-blue-700 font-semibold underline">ICPC & LeetCode Coding Tracks</a></li>
          </ul>
        </div>
      `);
    }, 300);
    return;
  }

  // 4. Course / Notes query
  const matchedCourse = aiCourses.find(c => 
    q.includes(c.code.toLowerCase()) || 
    q.includes(c.name.toLowerCase()) ||
    (q.includes('structures') && c.name.includes('Structures')) ||
    (q.includes('algorithm') && c.name.includes('Algorithms')) ||
    (q.includes('network') && c.name.includes('Networks')) ||
    (q.includes('database') && c.name.includes('Database')) ||
    (q.includes('operating') && c.name.includes('Operating'))
  );

  if (matchedCourse) {
    setTimeout(() => {
      appendBotMessage(`
        <div>
          <div class="font-bold text-blue-950">${matchedCourse.name} (${matchedCourse.code})</div>
          <div class="text-[11px] text-slate-600 mt-0.5">${matchedCourse.semester} • Credits: ${matchedCourse.credits}</div>
          <div class="mt-2 p-2 bg-slate-50 rounded text-[11px] space-y-1">
            <div>📄 <strong>Lecture Notes:</strong> ${matchedCourse.notes_count} units available</div>
            <div>📝 <strong>Past Exams:</strong> ${matchedCourse.question_papers} question paper sets</div>
            <div>🧪 <strong>Lab Manual:</strong> ${matchedCourse.lab_manual ? 'Approved Lab Exercises' : 'N/A'}</div>
          </div>
          <div class="mt-2">
            <a href="library.html" class="text-blue-700 font-semibold hover:underline">Go to Digital Library Course Page →</a>
          </div>
        </div>
      `);
    }, 300);
    return;
  }

  // 5. Research domain faculty search (e.g. Cloud, AI, Security)
  const matchingFaculty = aiFaculty.filter(f => 
    f.research_areas.some(a => a.toLowerCase().includes(q)) ||
    f.title.toLowerCase().includes(q) ||
    f.name.toLowerCase().includes(q)
  );

  if (matchingFaculty.length > 0) {
    setTimeout(() => {
      appendBotMessage(`
        <div>
          <div class="font-bold text-slate-900 mb-1">Found ${matchingFaculty.length} matching faculty members:</div>
          <div class="space-y-1.5 max-h-48 overflow-y-auto">
            ${matchingFaculty.slice(0, 4).map(f => `
              <div class="p-2 bg-slate-50 rounded border border-slate-200 flex justify-between items-center text-[11px]">
                <div>
                  <strong class="text-blue-950">${f.name}</strong>
                  <div class="text-[10px] text-slate-500">${f.designation.split('&')[0].trim()}</div>
                </div>
                <a href="flip.html?id=${f.id}" class="px-2 py-1 bg-blue-900 text-white rounded text-[10px] font-semibold">Book 📖</a>
              </div>
            `).join('')}
          </div>
          ${matchingFaculty.length > 4 ? `<div class="text-[10px] text-slate-500 mt-1">+ ${matchingFaculty.length - 4} more faculty in <a href="directory.html" class="text-blue-700 underline">Directory</a></div>` : ''}
        </div>
      `);
    }, 300);
    return;
  }

  // Default Fallback
  setTimeout(() => {
    appendBotMessage(`
      <div>
        <p class="mb-2">I searched the PSG CSE database for <strong>"${query}"</strong>.</p>
        <p class="text-[11px] text-slate-600 mb-2">You can explore our primary modules:</p>
        <div class="space-y-1 text-[11px]">
          <div>• <a href="directory.html" class="text-blue-700 underline font-semibold">Faculty Directory</a> (35 faculty profiles)</div>
          <div>• <a href="flip.html" class="text-blue-700 underline font-semibold">3D Digital Flip-Books</a></div>
          <div>• <a href="analytics.html" class="text-blue-700 underline font-semibold">Research Analytics Dashboard</a></div>
          <div>• <a href="library.html" class="text-blue-700 underline font-semibold">Digital Library Course Notes</a></div>
        </div>
      </div>
    `);
  }, 300);
}
