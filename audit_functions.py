import re

with open(r'C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\index.html', 'r', encoding='utf-8') as f:
    text = f.read()

onclicks = re.findall(r'onclick=["\']([^"\']+)["\']', text)
print(f'Total onclick attributes: {len(onclicks)}')

unique_calls = set()
for c in onclicks:
    statements = c.split(';')
    for stmt in statements:
        stmt = stmt.strip()
        if '(' in stmt:
            fn = stmt.split('(')[0].strip()
            if fn.startswith('window.'):
                fn = fn[7:]
            unique_calls.add(fn)

print(f'Unique functions invoked: {len(unique_calls)}')
missing = []
for fn in sorted(unique_calls):
    if fn in ['this.select', 'event.stopPropagation']:
        continue
    pattern = rf'(function\s+{fn}|window\.{fn}\s*=|let\s+{fn}\s*=|const\s+{fn}\s*=|var\s+{fn}\s*=)'
    if not re.search(pattern, text):
        missing.append(fn)

if missing:
    print('WARNING: The following functions may be missing definitions:')
    for m in missing:
        print(' -', m)
else:
    print('ALL onclick functions are properly defined in index.html!')
