import os, re

folder = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub"
for root, dirs, files in os.walk(folder):
    for f in files:
        if f.endswith(('.html', '.js', '.json')):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                content = fl.read()
                urls = re.findall(r'https?://[^\s"\'<>]+', content)
                for u in set(urls):
                    if any(k in u.lower() for k in ['psgtech.edu/events', 'vidwan', 'irins']):
                        print(f"{f}: {u}")
