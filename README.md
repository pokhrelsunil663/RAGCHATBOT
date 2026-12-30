# Saathi AI

A chat assistant with Chat, Study, Code and Writing modes (Streamlit + Gemini).

## Run on your computer
1. Install Python 3.10 or newer from python.org (Windows: tick "Add Python to PATH").
2. Unzip, then open a terminal inside the `saathi-ai` folder.
3. `python -m venv venv`
4. Activate: Windows `venv\Scripts\activate` | Mac/Linux `source venv/bin/activate`
5. `pip install -r requirements.txt`
6. `streamlit run app.py` and open http://localhost:8501

## Add the free API key
1. Get a key at https://aistudio.google.com/apikey
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
3. Paste your key inside the quotes and restart the app.

## Put it online
1. Create a GitHub repository and upload these files (including the `.streamlit` folder,
   but never `secrets.toml`).
2. Go to https://share.streamlit.io, create an app, pick the repository and `app.py`.
3. In Advanced settings > Secrets, paste `GEMINI_API_KEY = "your-key"`, then Deploy.

## Make it yours
Edit `APP_NAME`, `MODES` and `IDEAS` at the top of `app.py`.
