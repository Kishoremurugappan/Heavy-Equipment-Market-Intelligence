import csv
import os

from core import search

FIELDS = ["Name", "Website", "Email", "Phone", "Source", "Collected", "Verified", "Buyer", "Place"]

known = set()
if os.path.exists("leads.csv"):
    with open("leads.csv", encoding="utf-8") as f:
        known = {r["Website"] for r in csv.DictReader(f)}

fresh = []
with open("searches.csv", encoding="utf-8") as f:
    for q in csv.DictReader(f):
        query = f"{q['buyer']} company in {q['place']} official website contact"
        for row in search(os.environ["TAVILY_API_KEY"], query):
            if row["Website"] not in known:
                known.add(row["Website"])
                row.pop("Save")
                fresh.append({**row, "Buyer": q["buyer"], "Place": q["place"]})

header = not os.path.exists("leads.csv")
with open("leads.csv", "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, FIELDS)
    if header:
        w.writeheader()
    w.writerows(fresh)
print(f"{len(fresh)} new leads")
