import os, re

folder = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub"
print("Scanning project files for any external URLs...")
for root, dirs, files in os.walk(folder):
    for f in files:
        if f.endswith('.html') or f.endswith('.js') or f.endswith('.json'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8') as fl:
                content = fl.read()
                matches = re.findall(r'href=[\'"](https?://[^\'"]+)[\'"]', content)
                for m in matches:
                    if 'psgtech.edu' in m and m not in ['https://www.psgtech.edu', 'https://psgtech.edu', 'https://library.psgtech.ac.in']:
                        print(f"File {f}: Found external link -> {m}")
print("Scan completed!")
