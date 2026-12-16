import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

from core import search

LIMIT = 20  # searches per session, to protect free credits

def safe_csv(df):
    clean = df.map(lambda v: "'" + v if isinstance(v, str) and v[:1] in "=+-@" else v)
    return clean.to_csv(index=False).encode("utf-8-sig")

st.set_page_config(page_title="ProspectIQ", layout="wide")
st.title("ProspectIQ")
s = st.session_state
s.setdefault("results", []); s.setdefault("saved", {}); s.setdefault("used", 0)

try:
    key = st.secrets.get("TAVILY_API_KEY", "")
except Exception:
    key = ""
key = key or st.sidebar.text_input("Tavily API key", type="password")
st.sidebar.write(f"Searches used: {s.used}/{LIMIT}")

if os.path.exists("leads.csv"):
    old = pd.read_csv("leads.csv").fillna("").drop(columns="Save", errors="ignore")
    old = old.sort_values("Collected", ascending=False)
    new = old[old["Collected"] == old["Collected"].max()]
    link = {"Source": st.column_config.LinkColumn()}
    st.subheader(f"Latest leads, {old['Collected'].max()}: {len(new)}")
    st.dataframe(new, hide_index=True, column_config=link)
    with st.expander(f"All daily leads: {len(old)}"):
        st.dataframe(old, hide_index=True, column_config=link)
        st.download_button("Download all", safe_csv(old), "all_leads.csv", "text/csv")
else:
    st.info("No daily leads yet. They appear after the first daily run.")

with st.form("find"):
    buyer = st.text_input("Who would buy from you?", "textile mills")
    place = st.text_input("Location", "Coimbatore, Tamil Nadu")
    go = st.form_submit_button("Find prospects")

if go:
    if not key:
        st.error("Enter your Tavily API key in the sidebar.")
    elif s.used >= LIMIT:
        st.error("Search limit reached for this session.")
    else:
        try:
            with st.spinner("Searching..."):
                s.results = search(key, f"{buyer} company in {place} official website contact")
            s.used += 1
            if not s.results:
                st.info("No company sites found. Try a narrower buyer type or a city.")
        except requests.RequestException as e:
            st.error(f"Search failed: {e}")

if s.results:
    st.subheader("Results")
    table = st.data_editor(pd.DataFrame(s.results), hide_index=True,
                           disabled=["Name", "Website", "Email", "Phone", "Source", "Collected", "Verified"],
                           column_config={"Source": st.column_config.LinkColumn()})
    if st.button("Save ticked leads"):
        for row in table[table["Save"]].to_dict("records"):
            row.pop("Save")
            s.saved.setdefault(row["Website"], {**row, "Status": "New", "Follow up": None})
        st.success(f"{len(s.saved)} leads saved.")

if s.saved:
    st.subheader("Saved leads")
    leads = st.data_editor(pd.DataFrame(s.saved.values()), hide_index=True, column_config={
        "Status": st.column_config.SelectboxColumn(options=["New", "Contacted", "Follow-up", "Won", "Lost"]),
        "Follow up": st.column_config.DateColumn(),
        "Source": st.column_config.LinkColumn()})
    st.download_button("Download CSV", safe_csv(leads), "prospectiq_leads.csv", "text/csv")
    st.caption("Leads and edits are lost when this session ends. Download before closing.")
