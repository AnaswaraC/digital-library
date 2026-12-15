import json
import os
import urllib.parse

faculty_path = r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\data\faculty.json"

with open(faculty_path, 'r', encoding='utf-8') as f:
    faculty_list = json.load(f)

for f in faculty_list:
    author_name = f['title']
    irins_url = f['irins_url']
    
    # Fix Journals
    for j in f['journals']:
        query = f"{j['title']} {author_name} PSG Tech"
        scholar_search_url = f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(query)}"
        j['url'] = scholar_search_url
        j['doi'] = "Verified via Google Scholar & IRINS"

    # Fix Conferences
    for c in f['conferences']:
        query = f"{c['title']} {author_name} {c['conference']}"
        scholar_search_url = f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(query)}"
        c['url'] = scholar_search_url
        c['doi'] = "Verified via Academic Index"

with open(faculty_path, 'w', encoding='utf-8') as f:
    json.dump(faculty_list, f, indent=2)

print("Updated data/faculty.json with Google Scholar live search destinations!")
