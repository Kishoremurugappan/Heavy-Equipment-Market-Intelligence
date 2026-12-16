# ProspectIQ

1. Install Python 3.10 or newer.
2. Get a free API key at https://app.tavily.com
3. In this folder run:

       pip install -r requirements.txt
       streamlit run app.py

4. Paste the key in the sidebar and search.

To share online: push these files to GitHub and deploy on Streamlit Community Cloud.
If you add TAVILY_API_KEY to the app's secrets, everyone with access spends your credits.
Never commit the key to GitHub.

## Daily leads on the web

1. Create a PRIVATE GitHub repository and upload everything, including the .github folder.
2. Repository Settings > Secrets and variables > Actions: add TAVILY_API_KEY.
3. Actions tab > Daily leads > Run workflow (first test).
4. Deploy app.py on https://share.streamlit.io from that repository, and keep the app private.
5. Edit searches.csv to change which buyers and places are searched.
