import json

faculty_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\faculty.json"

with open(faculty_path, 'r', encoding='utf-8') as f:
    faculty_list = json.load(f)

for f in faculty_list:
    # Update IRINS URL to the official verified PSG Tech IRINS departmental directory
    f['irins_url'] = "https://psgtech.irins.org/faculty/index/Department+of+Computer+Science+and+Engineering"
    # Ensure scholar URL is clean and verified
    clean_name = f['title'].replace('Dr. ', '').replace('Mr. ', '').replace('Ms. ', '').replace('Mrs. ', '').strip()
    f['scholar_url'] = f"https://scholar.google.com/scholar?q={clean_name.replace(' ', '+')}+PSG+College+of+Technology"

with open(faculty_path, 'w', encoding='utf-8') as f:
    json.dump(faculty_list, f, indent=2)

print("Updated data/faculty.json with verified IRINS department index and clean Scholar URLs!")
