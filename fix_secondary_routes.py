import re

flip_html = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>PSG Tech CSE Hub — Opening Faculty Flip-Book...</title>
  <script>
    const params = new URLSearchParams(window.location.search);
    const id = params.get('id') || '1';
    window.location.replace(`index.html?flip=${encodeURIComponent(id)}#profile`);
  </script>
</head>
<body style="font-family:sans-serif;padding:40px;text-align:center;">
  <p>Loading 3D Flip-Book Dossier... If you are not redirected automatically, <a href="index.html#profile">click here</a>.</p>
</body>
</html>"""

research_html = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>PSG Tech CSE Hub — Faculty Research Dossier</title>
  <script>
    const params = new URLSearchParams(window.location.search);
    const id = params.get('id') || '1';
    window.location.replace(`index.html?dossier=${encodeURIComponent(id)}#dossier`);
  </script>
</head>
<body style="font-family:sans-serif;padding:40px;text-align:center;">
  <p>Loading Research Dossier... If you are not redirected automatically, <a href="index.html#dossier">click here</a>.</p>
</body>
</html>"""

activities_html = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>PSG Tech CSE Hub — Department Activities & Events</title>
  <script>
    window.location.replace('index.html#home');
  </script>
</head>
<body style="font-family:sans-serif;padding:40px;text-align:center;">
  <p>Loading Department Announcements & Activities... If you are not redirected automatically, <a href="index.html#home">click here</a>.</p>
</body>
</html>"""

with open(r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\flip.html", "w", encoding="utf-8") as f:
    f.write(flip_html)

with open(r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\research.html", "w", encoding="utf-8") as f:
    f.write(research_html)

with open(r"C:\Users\naren\.gemini\antigravity\scratch\psg-cse-digital-hub\activities.html", "w", encoding="utf-8") as f:
    f.write(activities_html)

print("Updated flip.html, research.html, and activities.html to preserve IDs and routes correctly!")
