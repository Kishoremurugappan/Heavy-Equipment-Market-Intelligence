import re
from datetime import date
from urllib.parse import urlparse

import requests

SKIP = ("indiamart", "justdial", "tradeindia", "sulekha", "linkedin", "facebook",
        "instagram", "youtube", "wikipedia", "google.")
ROLES = ("info", "sales", "contact", "enquiry", "enquiries", "purchase",
         "procurement", "office", "admin", "marketing", "support")

def contacts(text):
    emails = re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
    emails = sorted({e.lower() for e in emails if e.split("@")[0].lower() in ROLES})
    phones = re.findall(r"(?<!\d)(?:\+91[\s-]?[6-9]\d{4}[\s-]?\d{5}|0\d{2,4}-\d{6,8})(?!\d)", text)
    return ", ".join(emails[:3]), ", ".join(sorted(set(phones))[:3])

def search(key, query):
    r = requests.post("https://api.tavily.com/search",
                      headers={"Authorization": f"Bearer {key}"},
                      json={"query": query, "max_results": 10, "include_raw_content": True},
                      timeout=60)
    r.raise_for_status()
    rows, seen = [], set()
    for x in r.json().get("results", []):
        site = urlparse(x["url"]).netloc.removeprefix("www.")
        if site in seen or any(s in site for s in SKIP):
            continue
        seen.add(site)
        email, phone = contacts(f"{x.get('content') or ''} {x.get('raw_content') or ''}")
        rows.append({"Save": False, "Name": x.get("title", site), "Website": site,
                     "Email": email, "Phone": phone, "Source": x["url"],
                     "Collected": str(date.today()), "Verified": "No"})
    return rows

