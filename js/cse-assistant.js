/* PSG CSE Digital Knowledge Hub - Chat + Voice Assistant
 * --------------------------------------------------------------------------
 * Answers from the site's own data (faculty.json, library.json, conferences.json,
 * openResourcesData) and hands off to the OPAC and research tools with ready-made
 * search links. Runs fully in the browser - no API key, no server.
 *   Voice in : Web Speech API (SpeechRecognition)  - Chrome / Edge, needs https or localhost
 *   Voice out: Web Speech API (speechSynthesis)    - "Speak answers" toggle + per-answer button
 * Load AFTER the main inline scripts:  <script src="js/cse-assistant.js"></script>
 */
(function () {
  'use strict';

  /* ------------------------------------------------------------------ config */
  var OPAC_HOME = 'https://opac.psgtech.ac.in/';
  // Standard Koha search path. If your OPAC uses a different path, change only this line.
  function opacSearch(q) { return OPAC_HOME + 'cgi-bin/koha/opac-search.pl?q=' + encodeURIComponent(q); }

  var SUBSCRIBED = [
    { n: 'IEEE Xplore', u: 'https://ieeexplore.ieee.org', d: 'IEEE journals, conference proceedings and standards' },
    { n: 'ACM Digital Library', u: 'https://dl.acm.org', d: 'ACM journals, SIG proceedings and the Guide to Computing Literature' },
    { n: 'ScienceDirect', u: 'https://www.sciencedirect.com', d: 'Elsevier journals and books' },
    { n: 'SpringerLink', u: 'https://link.springer.com', d: 'Springer journals, books and LNCS / LNICST series' }
  ];

  // Paper-search tools: {name, url builder, what it is good for}
  var PAPER_TOOLS = [
    { n: 'Google Scholar', f: function (q) { return 'https://scholar.google.com/scholar?q=' + encodeURIComponent(q); }, d: 'widest coverage, citation counts' },
    { n: 'Semantic Scholar', f: function (q) { return 'https://www.semanticscholar.org/search?q=' + encodeURIComponent(q); }, d: 'AI-ranked results, TL;DR summaries' },
    { n: 'arXiv', f: function (q) { return 'https://arxiv.org/search/?searchtype=all&query=' + encodeURIComponent(q); }, d: 'free preprints (AI / ML / systems)' },
    { n: 'IEEE Xplore', f: function (q) { return 'https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=' + encodeURIComponent(q); }, d: 'IEEE papers (institutional access)' },
    { n: 'ACM Digital Library', f: function (q) { return 'https://dl.acm.org/action/doSearch?AllField=' + encodeURIComponent(q); }, d: 'ACM papers' },
    { n: 'DBLP', f: function (q) { return 'https://dblp.org/search?q=' + encodeURIComponent(q); }, d: 'computer-science bibliography, venues and authors' },
    { n: 'ScienceDirect', f: function (q) { return 'https://www.sciencedirect.com/search?qs=' + encodeURIComponent(q); }, d: 'Elsevier journals' },
    { n: 'SpringerLink', f: function (q) { return 'https://link.springer.com/search?query=' + encodeURIComponent(q); }, d: 'Springer journals and books' },
    { n: 'Crossref', f: function (q) { return 'https://search.crossref.org/?q=' + encodeURIComponent(q); }, d: 'find a DOI / verify a citation' }
  ];

  var RESEARCH_TOOLS = [
    { g: 'Find papers', i: [['Google Scholar', 'https://scholar.google.com'], ['Semantic Scholar', 'https://www.semanticscholar.org'], ['arXiv', 'https://arxiv.org'], ['DBLP', 'https://dblp.org']] },
    { g: 'PSG access', i: [['Library OPAC', OPAC_HOME], ['PSG IRINS (faculty research profiles)', 'https://psgtech.irins.org/'], ['Scopus', 'https://www.scopus.com/']] },
    { g: 'Where to publish', i: [['Scimago Journal Rank', 'https://www.scimagojr.com/'], ['DOAJ (open-access journals)', 'https://doaj.org/'], ['IEEE conference search', 'https://conferences.ieee.org/conferences_events/conferences/search'], ['WikiCFP (calls for papers)', 'http://www.wikicfp.com/cfp/']] },
    { g: 'Write and cite', i: [['Overleaf (LaTeX)', 'https://www.overleaf.com/'], ['Zotero (references)', 'https://www.zotero.org/'], ['ORCID (researcher ID)', 'https://orcid.org/']] }
  ];

  var STOP = ('a an the of on in for to and or is are was were be been do does did can could should would will you your me my i we us our ' +
    'please tell show give find get want need about with from by at as it this that these those any some what which who whom whose how many much ' +
    'there their his her him he she them they list all me ask search look looking details detail info information more latest recent new ' +
    'department cse psg tech college sir madam mam').split(' ');
  var TITLES = ['dr', 'mr', 'mrs', 'ms', 'prof', 'professor'];
  var INTENT_WORDS = ('paper papers publication publications published journal journals article articles research work works working ' +
    'faculty faculties staff expert experts teach teaches teaching book books opac catalogue catalog library syllabus notes question lab manual ' +
    'course courses semester credits conference conferences workshop workshops scholar citation citations review survey literature email contact mail ' +
    'professor professors head hod specialization specialisation area areas domain topic topics tool tools toolbox access login xplore resources resource').split(' ');

  /* -------------------------------------------------------------------- state */
  var FAC = [], PAPERS = [], COURSES = [], EXAMS = [];
  var ctx = { fac: null };
  var speakOn = false, listening = false, rec = null, ready = null;
  var el = {};

  /* ----------------------------------------------------------------- helpers */
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function safe(u) { return /^(https?:\/\/|[a-z0-9_\-\/]+\.html)/i.test(u || '') ? u : ''; }
  function A(u, t, cls) { return '<a href="' + esc(safe(u)) + '" target="_blank" rel="noopener noreferrer" class="' + (cls || 'text-primary font-semibold underline') + '">' + esc(t) + ' ↗</a>'; }
  function btn(cls, attrs, t) { return '<button type="button" ' + attrs + ' class="' + cls + '">' + t + '</button>'; }
  var BTN = 'px-2.5 py-1 bg-primary text-white text-[11px] font-semibold rounded-lg hover:bg-primary-container';
  var BTN2 = 'px-2.5 py-1 bg-surface-container text-primary text-[11px] font-semibold rounded-lg border border-outline-variant/50 hover:bg-surface-container-high';
  function toArr(v) { if (Array.isArray(v)) return v; if (!v) return []; return String(v).split(/[,;]/).map(function (s) { return s.trim(); }).filter(Boolean); }
  function tokens(s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9+#.\s]/g, ' ').replace(/\.(?=\s|$)/g, '').split(/\s+/).filter(function (w) { return w.length > 1 && STOP.indexOf(w) < 0; });
  }
  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  function chips() { return ''; } // quick-inquiry chips removed on purpose
  function say(html, speech, follow) { return { html: html + (follow ? chips(follow) : ''), speech: speech || '' }; }
  function strip(html) { return String(html).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); }

  /* -------------------------------------------------------------------- data */
  function loadData() {
    if (ready) return ready;
    function j(u) { return fetch(u + '?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(function () { return null; }); }
    ready = Promise.all([j('data/faculty.json'), j('data/library.json')]).then(function (r) {
      var fac = r[0] || window.facultyData || [];
      FAC = fac.map(function (f) {
        var nameTok = tokens(String(f.name || '').toLowerCase().split(/[^a-z]+/).filter(function (w) { return TITLES.indexOf(w) < 0 && w.length >= 3; }).join(' '));
        return {
          raw: f, id: Number(f.id), name: f.name || '', desig: f.designation || '', email: f.email || '',
          nameTok: nameTok, hod: f.isHod === true || f.isHod === 'True',
          areas: toArr(f.research_areas).concat(toArr(f.specialization)).concat(toArr(f.subject_expertise)),
          pubs: Number(f.publications || (f.metrics && f.metrics.publications_count) || 0),
          journals: Number(f.journals_count || 0), confs: Number(f.conferences_count || 0),
          scholar: f.scholar_url || '', scopus: f.scopus_url || '', irins: f.irins_url || '', orcid: f.orcid_id || ''
        };
      });
      PAPERS = [];
      FAC.forEach(function (F) {
        (F.raw.journals || []).forEach(function (p) { PAPERS.push({ t: p.title, y: p.year, v: p.journal, k: 'Journal', fac: F, u: p.url }); });
        (F.raw.conferences || []).forEach(function (p) { PAPERS.push({ t: p.title, y: p.year, v: p.conference, k: 'Conference', fac: F, u: p.url }); });
      });
      PAPERS = PAPERS.filter(function (p) { return p.t; });
      var L = r[1] || {};
      COURSES = L.courses || []; EXAMS = L.competitive_exams || [];
    });
    return ready;
  }

  /* ------------------------------------------------------------- retrieval */
  function findFaculty(q) {
    var qt = tokens(q).filter(function (t) { return INTENT_WORDS.indexOf(t) < 0 && TITLES.indexOf(t) < 0; });
    var best = 0, hits = [];
    FAC.forEach(function (F) {
      var s = 0;
      qt.forEach(function (t) { if (t.length >= 3 && F.nameTok.some(function (n) { return n === t || (t.length >= 4 && n.indexOf(t) === 0); })) s++; });
      if (s > 0) { hits.push({ F: F, s: s }); best = Math.max(best, s); }
    });
    return hits.filter(function (h) { return h.s === best; }).map(function (h) { return h.F; });
  }
  function topicTokens(q, exclude) {
    var ex = (exclude || []).reduce(function (a, F) { return a.concat(F.nameTok); }, []);
    return tokens(q).filter(function (t) { return INTENT_WORDS.indexOf(t) < 0 && TITLES.indexOf(t) < 0 && ex.indexOf(t) < 0; });
  }
  function facultyByTopic(tt) {
    if (!tt.length) return [];
    var need = Math.max(1, Math.ceil(tt.length / 2));
    return FAC.map(function (F) {
      var blob = F.areas.join(' ').toLowerCase(), s = tt.filter(function (t) { return blob.indexOf(t) >= 0; }).length;
      return { F: F, s: s };
    }).filter(function (x) { return x.s >= need; }).sort(function (a, b) { return b.s - a.s || b.F.pubs - a.F.pubs; }).map(function (x) { return x.F; });
  }
  function searchPapers(tt, only) {
    if (!tt.length) return only ? PAPERS.filter(function (p) { return p.fac === only; }).sort(function (a, b) { return (b.y || 0) - (a.y || 0); }) : [];
    var need = Math.max(1, Math.ceil(tt.length * 0.6));
    return PAPERS.filter(function (p) { return !only || p.fac === only; }).map(function (p) {
      var low = p.t.toLowerCase(); return { p: p, s: tt.filter(function (t) { return low.indexOf(t) >= 0; }).length };
    }).filter(function (x) { return x.s >= need; }).sort(function (a, b) { return b.s - a.s || (b.p.y || 0) - (a.p.y || 0); }).map(function (x) { return x.p; });
  }
  var GENERIC = ['data', 'computer', 'systems', 'system', 'design', 'analysis', 'with', 'engineering', 'science'];
  function findCourses(q) {
    var ql = q.toLowerCase(), byCode = COURSES.filter(function (c) { return ql.indexOf(String(c.code).toLowerCase()) >= 0; });
    if (byCode.length) return byCode;
    var qt = tokens(q).filter(function (t) { return INTENT_WORDS.indexOf(t) < 0 && GENERIC.indexOf(t) < 0; });
    if (!qt.length) return [];
    return COURSES.map(function (c) {
      var nt = tokens(c.name), s = qt.filter(function (t) { return nt.some(function (n) { return n === t || (t.length >= 4 && (n.indexOf(t) === 0 || t.indexOf(n) === 0 && n.length >= 4)); }); }).length;
      return { c: c, s: s };
    }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; }).map(function (x) { return x.c; });
  }

  /* ---------------------------------------------------------------- answers */
  function facCard(F) {
    ctx.fac = F;
    var links = [btn(BTN, 'data-act="faculty" data-id="' + F.id + '"', '📖 Open flip-book / dossier')];
    if (F.scholar) links.push(A(F.scholar, 'Scholar', BTN2)); if (F.scopus) links.push(A(F.scopus, 'Scopus', BTN2)); if (F.irins) links.push(A(F.irins, 'IRINS', BTN2));
    return '<div class="p-3 rounded-lg bg-surface-container-low border border-outline-variant/30 space-y-1">' +
      '<div class="font-bold text-primary text-sm">' + esc(F.name) + '</div>' +
      '<div class="text-[11px] text-secondary font-semibold">' + esc(F.desig) + (F.hod ? ' • Head of Department' : '') + '</div>' +
      (F.areas.length ? '<div class="text-[11px] text-on-surface-variant"><b>Areas:</b> ' + esc(uniq(F.areas).slice(0, 5).join(', ')) + '</div>' : '') +
      '<div class="text-[11px] text-on-surface-variant">' + (F.pubs ? F.pubs + ' publications' + (F.journals ? ' (' + F.journals + ' journals, ' + F.confs + ' conferences)' : '') : '') + '</div>' +
      (F.email ? '<div class="text-[11px]">✉ <a class="text-primary underline" href="mailto:' + esc(F.email) + '">' + esc(F.email) + '</a></div>' : '') +
      '<div class="flex flex-wrap gap-1.5 pt-1">' + links.join('') + '</div></div>';
  }
  function paperList(list, n) {
    return '<ol class="space-y-1.5 list-decimal pl-4">' + list.slice(0, n).map(function (p) {
      return '<li class="text-[12px]"><span class="font-semibold text-primary">' + esc(p.t) + '</span><br><span class="text-[11px] text-on-surface-variant">' +
        esc(p.fac.name) + ' • ' + esc(p.v || p.k) + (p.y ? ' • ' + esc(p.y) : '') + '</span> ' + (p.u ? A(p.u, 'find', 'text-primary text-[11px] underline') : '') + '</li>';
    }).join('') + '</ol>';
  }
  function toolLinks(q, names) {
    var list = PAPER_TOOLS.filter(function (t) { return !names || names.indexOf(t.n) >= 0; });
    return '<div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">' + list.map(function (t) {
      return '<div class="p-2 rounded-lg border border-outline-variant/30 bg-white text-[11px]">' + A(t.f(q), t.n) + '<div class="text-on-surface-variant">' + esc(t.d) + '</div></div>';
    }).join('') + '</div>';
  }

  function help() {
    return say('<div class="space-y-1.5"><div class="font-bold text-primary">Hello, I am the PSG Tech CSE assistant. Ask me about:</div>' +
      '<ul class="list-disc pl-4 text-[12px] space-y-0.5"><li><b>Faculty</b> - profiles, email, research areas, publications, who works on a topic</li>' +
      '<li><b>Campus</b> - where each lab and library is (E-Block, Y-Block), floors, and how to reach the college</li>' +
      '<li><b>College and department</b> - history, vision, mission, programmes</li>' +
      '<li><b>Library and research</b> - courses, syllabus, books (OPAC), e-resources, papers, exams, conferences</li></ul>' +
      '<div class="text-[11px] text-on-surface-variant">Type below, or tap the mic and speak. Switch on “Speak answers” to hear replies.</div></div>',
      'Hello, I am the PSG Tech C S E assistant. You can ask about faculty, where a lab or library is on campus, how to reach the college, the department, or library and research resources. Type, or tap the mic and speak.');
  }

  function facultyAnswer(facs, q, wantsPapers) {
    var F = facs[0], tt = topicTokens(q, facs);
    if (wantsPapers) {
      var list = searchPapers(tt, F);
      if (!list.length && tt.length) list = [];
      var head = list.length ? esc(F.name) + ' - ' + (tt.length ? 'papers matching “' + esc(tt.join(' ')) + '”' : 'recent publications') + ' (' + list.length + ' found)' : 'No paper titles matching that for ' + esc(F.name);
      return say('<div class="space-y-2">' + facCard(F) + '<div class="font-bold text-primary text-[12px]">' + head + '</div>' + (list.length ? paperList(list, 6) : '') + '</div>',
        list.length ? F.name + ' has ' + list.length + ' matching papers. The most recent is ' + list[0].t + ', ' + (list[0].y || '') + '.' : 'I could not find paper titles matching that for ' + F.name + '. Their full list is in the flip-book.',
        ['Email of ' + F.name, 'Who else works on ' + (F.areas[0] || 'AI') + '?']);
    }
    if (/\b(email|mail|contact)\b/i.test(q)) {
      return say('<div class="space-y-2">' + facCard(F) + '</div>', F.name + '. ' + (F.email ? 'Email: ' + F.email.replace('@', ' at ').replace(/\./g, ' dot ') : 'No email on record.'));
    }
    var cards = facs.slice(0, 4).map(facCard).join('');
    var sp = facs.length === 1 ? F.name + ' is ' + F.desig + (F.areas.length ? '. Research areas include ' + uniq(F.areas).slice(0, 3).join(', ') : '') + '.' : 'I found ' + facs.length + ' matching faculty members, starting with ' + F.name + '.';
    return say('<div class="space-y-2">' + cards + '</div>', sp, ['Papers by ' + F.name, 'Email of ' + F.name]);
  }

  function topicFacultyAnswer(tt, q) {
    var list = facultyByTopic(tt);
    var topic = tt.join(' ');
    if (!list.length) return null;
    return say('<div class="space-y-2"><div class="font-bold text-primary text-[12px]">' + list.length + ' CSE faculty work on “' + esc(topic) + '”:</div>' + list.slice(0, 5).map(facCard).join('') +
      (list.length > 5 ? '<div class="text-[11px] text-outline">+ ' + (list.length - 5) + ' more in the Faculty Directory.</div>' : '') + '</div>',
      list.length + ' faculty members work on ' + topic + '. The first is ' + list[0].name + (list[1] ? ', then ' + list[1].name : '') + '.',
      ['Papers on ' + topic, 'Search ' + topic + ' in OPAC']);
  }

  function researchAnswer(q) {
    var tt = topicTokens(q), topic = tt.join(' ') || q;
    var internal = searchPapers(tt), html = '<div class="space-y-3">';
    if (tt.length) {
      html += '<div><div class="font-bold text-primary text-[12px] mb-1">From PSG CSE faculty publications (' + internal.length + ' match):</div>' + (internal.length ? paperList(internal, 5) : '<div class="text-[11px] text-on-surface-variant">No CSE faculty paper titles mention this.</div>') + '</div>';
      html += '<div><div class="font-bold text-primary text-[12px] mb-1">Search “' + esc(topic) + '” across research databases:</div>' + toolLinks(topic) + '</div>';
    } else {
      html += '<div class="font-bold text-primary text-[12px]">Research toolbox</div>' + RESEARCH_TOOLS.map(function (g) {
        return '<div><div class="text-[11px] font-bold uppercase text-outline">' + esc(g.g) + '</div><div class="flex flex-wrap gap-x-3 gap-y-1 text-[12px]">' + g.i.map(function (i) { return A(i[1], i[0]); }).join('') + '</div></div>';
      }).join('') + '<div class="text-[11px] text-on-surface-variant">Tell me a topic (for example “papers on graph neural networks”) and I will search them all.</div>';
    }
    html += '</div>';
    return say(html, tt.length ? 'I found ' + internal.length + ' papers by PSG CSE faculty on ' + topic + '. I have also added search links for Google Scholar, IEEE, ACM, arXiv and more.' :
      'Here are the research tools: Google Scholar, Semantic Scholar, arXiv and DBLP for finding papers; the OPAC, IRINS and Scopus for PSG access; Scimago and DOAJ for choosing where to publish; and Overleaf and Zotero for writing.',
      tt.length ? ['Who works on ' + topic + '?', 'Search ' + topic + ' in OPAC'] : ['Papers on deep learning', 'Upcoming conferences']);
  }

  function opacAnswer(q) {
    var tt = tokens(q).filter(function (t) { return !/^(opac|catalogue|catalog|book|books|textbook|textbooks|library|isbn|borrow|available|availability|copy|copies)$/.test(t) && INTENT_WORDS.indexOf(t) < 0; });
    var topic = tt.join(' '), html = '<div class="space-y-2">';
    if (topic) {
      html += '<div class="p-3 rounded-lg bg-surface-container-low border border-outline-variant/30"><div class="font-bold text-primary text-sm">Library catalogue search: “' + esc(topic) + '”</div>' +
        '<div class="text-[11px] text-on-surface-variant mb-2">Opens the Dr. GRD Memorial Library OPAC in a new tab, where you can see titles, call numbers and availability.</div>' +
        A(opacSearch(topic), 'Search OPAC for “' + topic + '”', BTN) + ' ' + A(OPAC_HOME, 'OPAC home', BTN2) + '</div>';
    } else {
      html += '<div class="p-3 rounded-lg bg-surface-container-low border border-outline-variant/30"><div class="font-bold text-primary text-sm">Library catalogue (OPAC)</div>' +
        '<div class="text-[11px] text-on-surface-variant mb-2">Tell me a title, author or subject (for example “find a book on computer networks”) and I will search it for you.</div>' + A(OPAC_HOME, 'Open OPAC', BTN) + '</div>';
    }
    var cs = topic ? findCourses(topic) : [];
    if (cs.length) html += '<div class="text-[11px] text-on-surface-variant">Related course in the digital library: <b>' + esc(cs[0].name) + '</b> (' + esc(cs[0].code) + ') - ' + btn('text-primary underline font-semibold', 'data-act="view" data-view="digital-library"', 'open Digital Library') + '</div>';
    html += '<div class="text-[11px] text-on-surface-variant">I open the catalogue for you; I cannot see live availability from here.</div></div>';
    return say(html, topic ? 'I have prepared an OPAC search for ' + topic + '. Tap the button to see titles and availability in the library catalogue.' : 'Tell me a title, author or subject and I will search the library catalogue.', topic ? ['Papers on ' + topic, 'Who works on ' + topic + '?'] : ['Find a book on operating systems', 'Find a book on machine learning']);
  }

  function courseAnswer(cs) {
    var html = '<div class="space-y-2">' + cs.slice(0, 3).map(function (c) {
      return '<div class="p-3 rounded-lg bg-surface-container-low border border-outline-variant/30 space-y-1"><div class="font-bold text-primary text-sm">' + esc(c.name) + ' <span class="text-[11px] text-outline">(' + esc(c.code) + ')</span></div>' +
        '<div class="text-[11px] text-on-surface-variant">' + esc(c.semester) + ' • ' + esc(c.credits) + ' credits</div>' +
        '<div class="text-[11px]">📄 ' + esc(c.notes_count) + ' note units &nbsp; 📝 ' + esc(c.question_papers) + ' question-paper sets &nbsp; 🧪 ' + (c.lab_manual ? 'lab manual available' : 'no lab manual') + '</div></div>';
    }).join('') + btn(BTN, 'data-act="view" data-view="digital-library"', 'Open Digital Library') + ' ' + A(opacSearch(cs[0].name), 'Books on this in OPAC', BTN2) + '</div>';
    var c = cs[0];
    return say(html, c.name + ', code ' + c.code + ', ' + c.semester + ', ' + c.credits + ' credits. ' + c.notes_count + ' note units and ' + c.question_papers + ' question paper sets are in the digital library.', ['Papers on ' + tokens(c.name).slice(0, 2).join(' '), 'Who works on ' + tokens(c.name).slice(0, 2).join(' ') + '?']);
  }

  function examAnswer(q) {
    var ql = q.toLowerCase(), list = EXAMS.filter(function (e) { return (e.title + ' ' + e.desc).toLowerCase().split(/[^a-z]+/).some(function (w) { return w.length > 2 && ql.indexOf(w) >= 0 && STOP.indexOf(w) < 0 && ['exam', 'and', 'for'].indexOf(w) < 0; }); });
    if (!list.length) list = EXAMS;
    return say('<div class="space-y-1.5"><div class="font-bold text-primary text-[12px]">Competitive exam resources</div>' + list.slice(0, 5).map(function (e) {
      return '<div class="text-[12px]">• ' + A(e.url, e.title) + '<div class="text-[11px] text-on-surface-variant">' + esc(e.desc) + '</div></div>';
    }).join('') + '</div>', 'I found ' + list.length + ' exam resources, including ' + list[0].title + '.');
  }

  function libraryAnswer(q) {
    var ql = q.toLowerCase(), open = (typeof openResourcesData !== 'undefined' && openResourcesData) ? openResourcesData : [];
    var hits = open.filter(function (r) { var b = (r.name + ' ' + r.desc + ' ' + (r.tags || []).join(' ')).toLowerCase(); return tokens(q).some(function (t) { return t.length > 3 && INTENT_WORDS.indexOf(t) < 0 && b.indexOf(t) >= 0; }); });
    var sub = SUBSCRIBED.filter(function (s) { return ql.indexOf(s.n.split(' ')[0].toLowerCase()) >= 0; });
    if (!sub.length) sub = SUBSCRIBED;
    var html = '<div class="space-y-2"><div class="font-bold text-primary text-[12px]">Subscribed e-resources (PSG IP access)</div>' + sub.map(function (s) {
      return '<div class="text-[12px]">• ' + A(s.u, s.n) + ' <span class="text-[11px] text-on-surface-variant">- ' + esc(s.d) + '</span></div>';
    }).join('');
    if (hits.length) html += '<div class="font-bold text-primary text-[12px] pt-1">Open-access matches</div>' + hits.slice(0, 4).map(function (r) { return '<div class="text-[12px]">• ' + A(r.url, r.name) + ' <span class="text-[11px] text-on-surface-variant">- ' + esc(r.desc) + '</span></div>'; }).join('');
    html += '<div class="pt-1">' + A(OPAC_HOME, 'Library OPAC (books)', BTN2) + ' ' + btn(BTN, 'data-act="view" data-view="digital-library"', 'Open Digital Library') + '</div></div>';
    return say(html, 'The library gives access to ' + sub.map(function (s) { return s.n; }).slice(0, 4).join(', ') + ', plus the OPAC for books and open-access repositories.', ['Find a book on algorithms', 'Research tools for a literature review']);
  }

  function confAnswer() {
    var d = window.__confData, t = new Date(), today = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0');
    var up = ((d && d.events) || []).filter(function (e) { return e.end_date >= today; }).sort(function (a, b) { return a.start_date < b.start_date ? -1 : 1; });
    if (!up.length) {
      return say('<div class="space-y-1.5"><div class="text-[12px]">No upcoming conferences are listed on PSG CARE right now. New ones appear on the home page automatically.</div><div class="text-[12px]">' +
        A('https://psgcare.org/conference/', 'PSG CARE conferences', BTN2) + ' ' + A('http://www.wikicfp.com/cfp/', 'WikiCFP calls for papers', BTN2) + ' ' + A('https://conferences.ieee.org/conferences_events/conferences/search', 'IEEE conference search', BTN2) + '</div></div>',
        'No upcoming conferences are listed on PSG CARE right now. I have added links to WikiCFP and IEEE conference search.');
    }
    return say('<div class="space-y-1.5"><div class="font-bold text-primary text-[12px]">Upcoming conferences from PSG CARE</div>' + up.slice(0, 4).map(function (e) {
      var u = e.website_url || e.brochure_url || 'https://psgcare.org/conference/';
      return '<div class="p-2 rounded-lg border border-outline-variant/30 bg-white text-[12px]"><b>' + esc(e.title) + '</b><div class="text-[11px] text-on-surface-variant">' + esc(e.date_label) + (e.publisher ? ' • ' + esc(e.publisher) : '') + '</div>' +
        A(u, e.publisher === 'IEEE' ? 'Register on IEEE conference site' : 'Open conference page', 'text-primary text-[11px] underline') + (e.publication_url ? ' &nbsp; ' + A(e.publication_url, e.publisher === 'IEEE' ? 'IEEE Xplore' : 'Publication', 'text-primary text-[11px] underline') : '') + '</div>';
    }).join('') + '</div>', up.length + ' upcoming conferences. The next is ' + up[0].title + ', on ' + up[0].date_label + '.');
  }

  function statsAnswer(q) {
    var by = { prof: 0, assoc: 0, asst: 0 }; FAC.forEach(function (F) { by[F.raw.category] = (by[F.raw.category] || 0) + 1; });
    var total = FAC.reduce(function (s, F) { return s + F.pubs; }, 0);
    var top = FAC.slice().sort(function (a, b) { return b.pubs - a.pubs; }).slice(0, 3);
    return say('<div class="space-y-1 text-[12px]"><div class="font-bold text-primary">CSE department at a glance</div><div>• ' + FAC.length + ' faculty: ' + by.prof + ' professors, ' + by.assoc + ' associate professors, ' + by.asst + ' assistant professors</div>' +
      '<div>• ' + total + ' publications recorded in total</div><div>• Most publications: ' + top.map(function (F) { return esc(F.name) + ' (' + F.pubs + ')'; }).join(', ') + '</div></div>',
      'The department has ' + FAC.length + ' faculty and ' + total + ' recorded publications. ' + top[0].name + ' has the most, with ' + top[0].pubs + '.', ['Who is the head of department?']);
  }

  function fallback(q) {
    return say('<div class="space-y-2"><div class="text-[12px]">I could not find a direct answer in the department data for <b>“' + esc(q) + '”</b>. You can try these:</div>' +
      toolLinks(q, ['Google Scholar', 'Semantic Scholar', 'IEEE Xplore']) + '<div>' + A(opacSearch(q), 'Search the library OPAC', BTN2) + '</div></div>',
      'I could not find that in the department data, so I have added search links for Google Scholar, Semantic Scholar, IEEE Xplore and the library catalogue.', ['What can you do?', 'Who works on machine learning?']);
  }

  /* ------------------------------------------------------------ campus guide */
  // Edit this section when a lab moves or a new room is added.
  var CAMPUS = {
    address: 'Avinashi Road, Peelamedu, Coimbatore, Tamil Nadu 641004',
    postBox: 'Post Box No. 1611',
    hours: 'Monday to Friday 8:30 AM to 5:00 PM, and Saturday 8:30 AM to 1:00 PM',
    gate: 'Visitors report to Main Security Gate 1 with a government-issued photo ID',
    dir: 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent('PSG College of Technology, Avinashi Road, Peelamedu, Coimbatore 641004'),
    view: 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent('PSG College of Technology, Peelamedu, Coimbatore')
  };
  // needsIntent: names that are also used for site sections (e.g. "digital library"), so they only count as a location question when the person asks where / which floor / how to reach.
  var PLACES = [
    { n: 'Digital Library', b: 'E-Block', f: '4th floor', fl: 4, kind: 'Library', re: /digital\s*lib/, needsIntent: true },
    { n: 'Department Library', b: 'E-Block', f: '4th floor', fl: 4, kind: 'Library', re: /(dept|department|cse)\s*lib/ },
    { n: 'Programming Lab', b: 'E-Block', f: '1st floor', fl: 1, kind: 'Lab', re: /programming\s*lab/ },
    { n: 'GRD Lab', b: 'E-Block', f: '1st floor', fl: 1, kind: 'Lab', re: /\bgrd\b/ },
    { n: 'Hardware Lab', b: 'E-Block', f: '1st floor', fl: 1, kind: 'Lab', re: /hardware/ },
    { n: 'SCPS Lab', b: 'E-Block', f: '3rd floor', fl: 3, kind: 'Lab', re: /\bscps\b/ },
    { n: '3AI Lab', b: 'E-Block', f: '3rd floor', fl: 3, kind: 'Lab', re: /\b3\s*-?\s*ai\b|\bthree\s*ai\b/ },
    { n: 'AI Consortium team', b: 'E-Block', f: '3rd floor', fl: 3, kind: 'Team', re: /consortium/ },
    { n: 'College Library', b: 'Y-Block', f: '', fl: 0, kind: 'Library', re: /(college|central|main|psg)\s*lib/ }
  ];
  var ICON = { Library: 'local_library', Lab: 'science', Team: 'groups' };

  function normCampus(q) {
    return String(q || '').toLowerCase().replace(/\be[\s-]*block\b/g, 'eblock').replace(/\by[\s-]*block\b/g, 'yblock').replace(/[?!,]/g, ' ');
  }
  function floorOf(ql) {
    if (/\b(1st|first|1)\s*floor\b|\bfloor\s*1\b/.test(ql)) return 1;
    if (/\b(2nd|second|2)\s*floor\b|\bfloor\s*2\b/.test(ql)) return 2;
    if (/\b(3rd|third|3)\s*floor\b|\bfloor\s*3\b/.test(ql)) return 3;
    if (/\b(4th|fourth|4)\s*floor\b|\bfloor\s*4\b/.test(ql)) return 4;
    return 0;
  }
  function blockOf(ql) { return /\beblock\b/.test(ql) ? 'E-Block' : (/\byblock\b/.test(ql) ? 'Y-Block' : ''); }

  function placeSpeech(P) { return 'The ' + P.n + ' is ' + (P.f ? 'on the ' + P.f + ' of ' : 'in ') + P.b + '.'; }
  function placesAnswer(list, title, hide) {
    hide = hide || {};
    list = list.slice().sort(function (a, b) { return a.b === b.b ? a.fl - b.fl : (a.b < b.b ? -1 : 1); });
    var rows = list.map(function (P) {
      return '<li class="flex items-start gap-2"><span class="material-symbols-outlined text-secondary text-[18px] shrink-0">' + (ICON[P.kind] || 'place') + '</span>' +
        '<span><b class="text-primary">' + esc(P.n) + '</b><br><span class="text-on-surface-variant">' + esc(P.b) + (P.f ? ' · ' + esc(P.f) : '') + '</span></span></li>';
    }).join('');
    var html = '<div class="space-y-2"><div class="font-bold text-primary">' + esc(title) + '</div><ul class="space-y-1.5 text-[12px]">' + rows + '</ul>' +
      '<div class="text-[11px] text-on-surface-variant">PSG College of Technology, Peelamedu campus.</div>' +
      '<div class="flex flex-wrap gap-1.5 pt-1">' + A(CAMPUS.dir, 'Directions to campus', BTN) + '</div></div>';
    var speech = list.length === 1 ? placeSpeech(list[0]) : title + '. ' + list.map(function (P) { return [P.n, hide.b ? '' : P.b, hide.f ? '' : P.f].filter(Boolean).join(', '); }).join('. ') + '.';
    return say(html, speech);
  }
  function reachAnswer() {
    var html = '<div class="space-y-2"><div class="font-bold text-primary">Getting to PSG College of Technology</div>' +
      '<div class="text-[12px] space-y-1"><div><b>Address:</b> ' + esc(CAMPUS.address) + ' (' + esc(CAMPUS.postBox) + ')</div>' +
      '<div><b>Campus hours:</b> ' + esc(CAMPUS.hours) + '</div><div><b>Entry:</b> ' + esc(CAMPUS.gate) + '</div>' +
      '<div><b>Distance:</b> about 8 km from Coimbatore Railway Station and 5 km from the airport (per psgtech.edu).</div>' +
      '<div class="text-on-surface-variant">Open Directions for live bus, train, flight or car routes from wherever you are.</div></div>' +
      '<div class="flex flex-wrap gap-1.5 pt-1">' + A(CAMPUS.dir, 'Directions', BTN) + A(CAMPUS.view, 'View on map', BTN2) +
      btn(BTN2, 'data-act="modal" data-modal="campus-visit-modal"', 'Campus visiting guide') + '</div>' +
      '<div class="text-[11px] text-on-surface-variant">Inside the campus, ask me where a lab or library is, for example the Digital Library or the Programming Lab.</div></div>';
    return say(html, 'PSG College of Technology is on Avinashi Road, Peelamedu, Coimbatore. The campus is about 8 kilometres from Coimbatore Railway Station and 5 kilometres from the airport. Open Directions for live routes from where you are. The campus is open Monday to Friday, 8:30 AM to 5 PM, and Saturday, 8:30 AM to 1 PM. Visitors report to Main Security Gate 1 with a photo ID.');
  }
  function campusAnswer(q) {
    var ql = normCampus(q);
    var locIntent = /\b(where|location|located|locate|situated|which (floor|block)|what floor|floor|find|reach|way to|route|directions?|navigate|how (do|can|to)|take me|go to|going to)\b/.test(ql);
    var named = PLACES.filter(function (P) { return P.re.test(ql) && (!P.needsIntent || locIntent); });
    if (named.length) return placesAnswer(named, named.length === 1 ? named[0].n : 'Here is where they are');
    var fl = floorOf(ql), bl = blockOf(ql);
    if ((fl || bl) && !/\b(faculty|professors?|papers?|publications?)\b/.test(ql)) {
      var hit = PLACES.filter(function (P) { return (!bl || P.b === bl) && (!fl || P.fl === fl); });
      var label = (fl ? ['', '1st', '2nd', '3rd', '4th'][fl] + ' floor' : '') + (fl && bl ? ' of ' : '') + bl;
      if (hit.length) return placesAnswer(hit, (bl && !fl ? 'In the ' : 'On the ') + label, { b: !!bl, f: !!fl });
      return say('<div class="text-[12px]">I do not have any rooms listed for the ' + esc(label) + '. I know the E-Block (1st, 3rd and 4th floors) and the Y-Block library. Ask me about a lab or library by name.</div>',
        'I do not have any rooms listed for the ' + label + '. I know the E-Block and the Y-Block library. Ask me about a lab or library by name.');
    }
    if (/\blibrar/.test(ql) && locIntent) return placesAnswer(PLACES.filter(function (P) { return P.kind === 'Library'; }), 'Libraries on campus');
    if (/\b(labs?|laboratories)\b/.test(ql) && (locIntent || /\b(list|all|what|which|how many|available|have)\b/.test(ql)))
    { var r = placesAnswer(PLACES.filter(function (P) { return P.kind !== 'Library'; }), 'Labs and teams I know about');
      r.html += '<div class="text-[11px] text-on-surface-variant pt-1">Department lab areas listed by the college: open source systems, networks, software engineering, cloud computing, embedded systems, AI and big data analytics, plus a centre of excellence in assistive technologies.</div>';
      return r; }
    if (/\b(route|routes|directions?|how (do i|can i|to) (get|reach|come|travel|go)|reach (the )?(college|campus|psg)|address|map|bus|train|railway|airport|where is (psg|the college|the campus)|campus location|visit(ing)?|main gate|gate 1|gate pass)\b/.test(ql)) return reachAnswer();
    return null;
  }

  /* --------------------------------------------------- college and department */
  var SRC_ABOUT = 'https://psgtech.edu/abtcllg.php';
  function vmAnswer(ql) {
    ql = ql || '';
    var wantCollege = /\b(college|institution|institute|psg tech|psgtech)\b/.test(ql), wantDept = /\b(department|dept|cse|computer)\b/.test(ql);
    var college = '<div class="space-y-1"><div class="font-bold text-primary">PSG College of Technology</div>' +
      '<div><b>Vision:</b> To be recognised as one of the leaders in engineering education, research and application of knowledge to benefit society.</div>' +
      '<div><b>Mission:</b> Provide world-class engineering education, foster research and development, evolve innovative applications of technology, encourage entrepreneurship, and mould young men and women capable of assuming leadership of the society for the betterment of the country.</div>' +
      '<div>' + A(SRC_ABOUT, 'Source: psgtech.edu', BTN2) + '</div></div>';
    var dept = '<div class="space-y-1"><div class="font-bold text-primary">Department of Computer Science and Engineering</div>' +
      '<div><b>Vision:</b> To become a global leader in education and research in the field of Computer Science and Engineering for industrial and societal benefit.</div>' +
      '<div><b>Mission:</b></div><ul class="list-disc pl-4 space-y-0.5"><li>Provide high-quality education to develop professionally competent engineers in the field of computer science and engineering.</li>' +
      '<li>Encourage innovative solutions to societal problems with emerging technologies.</li>' +
      '<li>Foster research and development, encourage entrepreneurial and leadership skills for societal benefit.</li></ul></div>';
    var sCollege = 'The college vision is to be recognised as one of the leaders in engineering education, research and application of knowledge to benefit society. Its mission is to provide world-class engineering education, foster research and development, evolve innovative applications of technology, encourage entrepreneurship, and mould leaders for the betterment of the country.';
    var sDept = 'The department vision is to become a global leader in education and research in computer science and engineering for industrial and societal benefit. Its mission is to provide high-quality education, encourage innovative solutions to societal problems with emerging technologies, and foster research, entrepreneurship and leadership.';
    if (wantCollege && !wantDept) return say('<div class="text-[12px]">' + college + '</div>', sCollege);
    if (wantDept && !wantCollege) return say('<div class="text-[12px]">' + dept + '</div>', sDept);
    return say('<div class="text-[12px] space-y-3">' + college + dept + '</div>', sCollege + ' ' + sDept);
  }
  function aboutAnswer() {
    var n = FAC.length;
    return say('<div class="space-y-1.5 text-[12px]"><div class="font-bold text-primary">PSG College of Technology</div><ul class="list-disc pl-4 space-y-0.5">' +
      '<li>Government-aided, autonomous, affiliated to Anna University and ISO 9001:2015 certified. Founded by the PSG &amp; Sons’ Charities Trust (1926); the college was established in 1951 on the same campus as the PSG Industrial Institute.</li>' +
      '<li>About 8 km from Coimbatore Railway Station and 5 km from the airport, on a 45-acre campus.</li>' +
      '<li>About 8,500 students, 15 engineering and technology departments, 21 undergraduate and 24 postgraduate programmes, and 505+ research scholars.</li>' +
      '<li>Autonomous status since 1978-79, so the college sets its own curricula and evaluation.</li></ul>' +
      '<div class="font-bold text-primary pt-1">Department of Computer Science and Engineering</div><ul class="list-disc pl-4 space-y-0.5">' +
      '<li>Established in 1987' + (n ? ', with ' + n + ' full-time faculty in this directory' : '') + '.</li>' +
      '<li>Programmes: B.E. Computer Science and Engineering, B.E. Computer Science and Engineering (AI and ML), M.E. Computer Science and Engineering, and Ph.D.</li>' +
      '<li>Lab areas: open source systems, networks, software engineering, cloud computing, embedded systems, artificial intelligence and big data analytics, plus a centre of excellence in assistive technologies.</li></ul>' +
      '<div class="text-[11px] text-on-surface-variant">College figures are from psgtech.edu and can change. This hub lists the department as NBA Tier-1 accredited and the institution as NAAC A++.</div>' +
      '<div class="flex flex-wrap gap-1.5 pt-1">' + A(SRC_ABOUT, 'About the college (psgtech.edu)', BTN2) + btn(BTN2, 'data-act="view" data-view="directory"', 'Faculty directory') + '</div></div>',
      'PSG College of Technology is a government-aided, autonomous institution affiliated to Anna University. It was founded by the PSG and Sons Charities Trust in 1926, and the college was established in 1951. It is about 8 kilometres from Coimbatore Railway Station and 5 kilometres from the airport, on a 45-acre campus, with about 8,500 students and 15 engineering departments. The computer science department was established in 1987' + (n ? ' and has ' + n + ' faculty in this directory' : '') + '. It offers B.E. in computer science, B.E. in computer science with AI and ML, M.E., and Ph.D.');
  }
  function principalAnswer() {
    return say('<div class="text-[12px]">Dr K Prakasan is listed as Principal of PSG College of Technology on the college website. ' + A(SRC_ABOUT, 'Source: psgtech.edu', BTN2) + '</div>',
      'Dr K Prakasan is listed as the Principal of PSG College of Technology on the college website.');
  }
  function listFaculty() {
    var order = { prof: 0, assoc: 1, asst: 2 };
    var list = FAC.slice().sort(function (a, b) { return (order[a.raw.category] || 3) - (order[b.raw.category] || 3) || a.name.localeCompare(b.name); });
    var rows = list.map(function (F) {
      return '<li><button type="button" data-act="faculty" data-id="' + F.id + '" class="text-primary font-semibold hover:underline text-left">' + esc(F.name) + '</button> <span class="text-on-surface-variant">· ' + esc(F.desig) + '</span></li>';
    }).join('');
    return say('<div class="space-y-1.5"><div class="font-bold text-primary">' + list.length + ' faculty members</div><ul class="text-[12px] space-y-0.5">' + rows + '</ul><div class="text-[11px] text-on-surface-variant">Tap a name to open the profile.</div></div>',
      'There are ' + list.length + ' faculty members in the department directory. I have listed them on screen. Tap a name to open the profile, or ask me about any one of them.');
  }

  /* ------------------------------------------------------------------ router */
  var RE = {
    greet: /^(hi|hello|hey|namaste|vanakkam|good (morning|afternoon|evening)|help|what can you do|what can you help)/i,
    thanks: /^(thanks|thank you|ok thanks)/i,
    opac: /\b(opac|catalog(ue)?|books?|textbooks?|isbn|call number|borrow|koha|grd)\b/i,
    conf: /\b(conferences?|workshops?|cfp|call for papers|symposium|deadline|events?)\b/i,
    exam: /\b(gate|tancet|ceeta|ugc|net|gre|exams?|placements?|competitive)\b/i,
    papers: /\b(papers?|publications?|published|journals?|articles?|research|work|scholar|citations?)\b/i,
    research: /\b(papers?|publications?|literature|survey|review|arxiv|dblp|scopus|scholar|bibtex|cite|citation|ieee|acm|where to publish|journal finder|research tools?|plagiarism|references?)\b/i,
    who: /\b(who|faculty|professors?|staff|experts?|teach(es)?|works? on|working on|specializ|specialis|hod|head)\b/i,
    stats: /\b(how many|total|count|number of|most publications|highest)\b/i,
    course: /\b(syllabus|notes|question papers?|lab manuals?|semester|credits?|course)\b/i,
    lib: /\b(digital library|e-?resources?|e-?journals?|subscribed|sciencedirect|ndli|shodhganga|swayam|nptel|open access|repository)\b|\b(ieee|acm|springer)\b.*\b(access|login|subscri\w*|library)\b|\baccess\b.*\b(ieee|acm|springer)\b/i
  };

  function route(q) {
    var ql = q.toLowerCase().trim();
    if (RE.greet.test(ql)) return help();
    if (RE.thanks.test(ql)) return say('You are welcome! Ask me anything else about the CSE department, the library or research.', 'You are welcome. Ask me anything else.');
    var cp = campusAnswer(q); if (cp) return cp;
    if (/\b(hod|head of (the )?department|who is the head)\b/.test(ql)) { var h = FAC.filter(function (F) { return F.hod; }); if (h.length) return facultyAnswer(h, q, false); }
    var facs = findFaculty(q);
    if (!facs.length && /\b(his|her|their|him)\b/.test(ql) && ctx.fac) facs = [ctx.fac];
    if (RE.opac.test(ql) && !facs.length) return opacAnswer(q);
    if (facs.length) return facultyAnswer(facs, q, RE.papers.test(ql));
    if (/\b(vision|mission)\b/.test(ql)) return vmAnswer(ql);
    if (/\bprincipal\b/.test(ql)) return principalAnswer();
    if (/\b(how many|number of|total|strength|size|acres)\b/.test(ql) && /\b(students?|departments?|programmes?|acres|campus|research scholars)\b/.test(ql) && /\b(psg|college|campus|institution)\b/.test(ql)) return aboutAnswer();
    if (/\b(about|history|founded|established|autonomous|affiliat\w*|accredit\w*|naac|nba|programmes?|tell me about)\b/.test(ql) && /\b(psg|college|department|cse|institution|institute)\b/.test(ql) && !RE.papers.test(ql)) return aboutAnswer();
    if (/\b(list|all|show|every|names?)\b/.test(ql) && /\b(faculty|faculties|professors|staff|teachers)\b/.test(ql) && !/\b(papers?|publications?)\b/.test(ql)) return listFaculty();
    if (RE.stats.test(ql) && /\b(faculty|professors?|publications?|staff)\b/.test(ql)) return statsAnswer(q);
    if (RE.conf.test(ql)) return confAnswer();
    if (RE.exam.test(ql)) return examAnswer(q);
    if (RE.who.test(ql) && !RE.course.test(ql)) { var r = topicFacultyAnswer(topicTokens(q), q); if (r) return r; }
    var cs = findCourses(q);
    if (cs.length && (RE.course.test(ql) || !RE.research.test(ql))) return courseAnswer(cs);
    if (RE.lib.test(ql)) return libraryAnswer(q);
    if (RE.research.test(ql)) return researchAnswer(q);
    if (RE.lib.test(ql)) return libraryAnswer(q);
    var tt = topicTokens(q);
    var tf = tt.length ? topicFacultyAnswer(tt, q) : null;
    if (tf) return tf;
    return fallback(q);
  }

  /* ------------------------------------------------------------------- audio */
  function pickVoice() {
    var vs = window.speechSynthesis ? speechSynthesis.getVoices() : [];
    return vs.filter(function (v) { return /en-IN/i.test(v.lang); })[0] || vs.filter(function (v) { return /^en/i.test(v.lang); })[0] || null;
  }
  function speak(text) {
    if (!('speechSynthesis' in window) || !text) return;
    stopSpeaking();
    text = String(text).replace(/\b(Dr|Mr|Mrs|Ms|Prof)\./g, '$1');
    var parts = String(text).match(/[^.!?]+[.!?]*/g) || [text];
    // Chrome can drop the first utterance if speak() runs right after cancel(), so wait a moment.
    setTimeout(function () {
      if (speechSynthesis.paused) speechSynthesis.resume();
      parts.forEach(function (p) {
        if (!p.trim()) return;
        var u = new SpeechSynthesisUtterance(p.trim()); u.lang = 'en-IN'; u.rate = 1; var v = pickVoice(); if (v) u.voice = v;
        speechSynthesis.speak(u);
      });
    }, 150);
  }
  function stopSpeaking() { if ('speechSynthesis' in window) speechSynthesis.cancel(); }

  function setListening(on) {
    listening = on;
    el.mic.className = 'p-2.5 rounded-xl border shrink-0 transition-colors ' + (on ? 'border-red-400 bg-red-50 text-red-600 animate-pulse' : 'border-outline-variant/60 bg-white text-primary hover:bg-surface-container');
    el.mic.querySelector('span').textContent = on ? 'settings_voice' : 'mic';
    el.status.classList.toggle('hidden', !on);
  }
  function startMic() {
    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { bot(say('Voice input is not supported in this browser. Please use Chrome or Edge, or type your question.', '')); return; }
    if (listening) { try { rec.stop(); } catch (e) { } return; }
    stopSpeaking();
    rec = new SR(); rec.lang = 'en-IN'; rec.interimResults = true; rec.continuous = false;
    rec.onstart = function () { setListening(true); };
    rec.onresult = function (e) {
      var t = ''; for (var i = 0; i < e.results.length; i++) t += e.results[i][0].transcript;
      el.input.value = t;
      if (e.results[e.results.length - 1].isFinal) { try { rec.stop(); } catch (x) { } el.input.value = ''; ask(t, true); }
    };
    rec.onerror = function (e) {
      setListening(false);
      var m = e.error === 'not-allowed' || e.error === 'service-not-allowed' ? 'Microphone permission was blocked. Allow the microphone for this site (voice needs https or localhost), or type your question.' :
        e.error === 'no-speech' ? 'I did not hear anything. Tap the mic and try again.' : 'Voice input stopped (' + e.error + '). You can type your question.';
      bot(say(esc(m), ''));
    };
    rec.onend = function () { setListening(false); };
    try { rec.start(); } catch (err) { setListening(false); }
  }

  /* --------------------------------------------------------------------- UI */
  function scroll() { el.log.scrollTop = el.log.scrollHeight; }
  function user(t) {
    var d = document.createElement('div'); d.className = 'flex justify-end';
    d.innerHTML = '<div class="bg-primary text-white px-3 py-2 rounded-2xl rounded-tr-sm text-sm max-w-[85%]">' + esc(t) + '</div>';
    el.log.appendChild(d); scroll();
  }
  function bot(ans, viaVoice) {
    var d = document.createElement('div'); d.className = 'flex items-start gap-2';
    var spoken = ans.speech || strip(ans.html);
    d.innerHTML = '<div class="w-7 h-7 rounded-full bg-primary text-secondary flex items-center justify-center shrink-0"><span class="material-symbols-outlined text-[16px]">smart_toy</span></div>' +
      '<div class="bg-white border border-outline-variant/30 rounded-2xl rounded-tl-sm px-3 py-2.5 text-sm text-on-surface max-w-[88%] min-w-0 shadow-sm">' + ans.html +
      (ans.speech ? '<div class="pt-1.5 mt-1.5 border-t border-outline-variant/20"><button type="button" data-act="read" class="text-[11px] text-outline hover:text-primary flex items-center gap-1"><span class="material-symbols-outlined text-[14px]">volume_up</span>Read aloud</button></div>' : '') + '</div>';
    d._speech = spoken; el.log.appendChild(d); scroll();
    if (viaVoice || speakOn) speak(spoken);
  }
  function ask(q, viaVoice) {
    q = String(q || '').trim(); if (!q) return;
    user(q); stopSpeaking();
    loadData().then(function () {
      var ans; try { ans = route(q); } catch (e) { console.error(e); ans = say('Sorry, something went wrong while answering that. Please try rephrasing.', 'Sorry, something went wrong.'); }
      bot(ans, viaVoice);
    });
  }
  function clearChat() { stopSpeaking(); el.log.innerHTML = ''; bot(help()); }

  function init() {
    el.log = document.getElementById('ai-chat-log'); if (!el.log) return;
    el.input = document.getElementById('ai-chat-input'); el.mic = document.getElementById('ai-chat-mic');
    el.status = document.getElementById('ai-chat-status'); el.speak = document.getElementById('ai-chat-speak');
    document.getElementById('ai-chat-form').addEventListener('submit', function (e) { e.preventDefault(); var q = el.input.value; el.input.value = ''; ask(q, false); });
    el.mic.addEventListener('click', startMic);
    document.getElementById('ai-chat-stop').addEventListener('click', stopSpeaking);
    document.getElementById('ai-chat-clear').addEventListener('click', clearChat);
    el.speak.addEventListener('click', function () {
      speakOn = !speakOn; el.speak.setAttribute('aria-pressed', String(speakOn));
      el.speak.className = 'px-2.5 py-1 rounded-full text-[11px] font-semibold border flex items-center gap-1 ' + (speakOn ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white text-primary border-outline-variant/60');
      el.speak.querySelector('.lbl').textContent = speakOn ? 'Speaking: on' : 'Speak answers: off';
      if (!speakOn) stopSpeaking();
    });
    document.getElementById('ai-assistant-modal').addEventListener('click', function (e) {
      var b = e.target.closest('[data-q],[data-act]'); if (!b) return;
      if (b.dataset.q) return ask(b.dataset.q, false);
      var act = b.dataset.act;
      if (act === 'read') return speak(b.closest('.flex.items-start')._speech);
      if (act === 'faculty') { if (window.closeModal) closeModal('ai-assistant-modal'); if (window.selectFacultyAndShow) selectFacultyAndShow(Number(b.dataset.id)); }
      if (act === 'modal') { if (window.closeModal) closeModal('ai-assistant-modal'); if (window.openModal) openModal(b.dataset.modal); return; }
      if (act === 'view') { if (window.closeModal) closeModal('ai-assistant-modal'); if (window.showView) showView(b.dataset.view); }
    });
    // stop talking when the window is closed
    new MutationObserver(function () { var m = document.getElementById('ai-assistant-modal'); if (m && (m.style.display === 'none' || m.classList.contains('hidden'))) { stopSpeaking(); if (listening && rec) try { rec.stop(); } catch (e) { } } })
      .observe(document.getElementById('ai-assistant-modal'), { attributes: true, attributeFilter: ['style', 'class'] });
    if ('speechSynthesis' in window) speechSynthesis.onvoiceschanged = function () { };
    loadData(); bot(help());
  }

  // Keep old global entry points working (other buttons / pages may still call them)
  window.executeAiAssistantQuery = function () { var i = document.getElementById('ai-chat-input'); if (i && i.value) { var q = i.value; i.value = ''; ask(q, false); } };
  window.setAiQueryChip = function (q) { ask(q, false); };
  window.clearAiAssistant = function () { if (el.log) clearChat(); };
  window.toggleVoiceRecognition = function () { if (el.mic) startMic(); };
  window.stopVoiceRecognition = function () { if (rec) try { rec.stop(); } catch (e) { } };
  window.PSG_AI = { ask: ask, route: function (q) { return loadData().then(function () { return route(q); }); } };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();