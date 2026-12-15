import os

folder = r"C:\Users\naren\.gemini\antigravity\scratch"
for root, dirs, files in os.walk(folder):
    for f in files:
        if f.endswith(('.html', '.js', '.py')):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                c = fl.read()
                if "IRINS Record" in c:
                    print("Found 'IRINS Record' in:", p)
                if "210 indexed" in c:
                    print("Found '210 indexed' in:", p)
                if "Department Activities & Events" in c:
                    print("Found 'Department Activities & Events' in:", p)
