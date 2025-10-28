# 🎬 Influencer / UGC Brief Generator (Streamlit)

Create structured creator briefs from campaign inputs — hooks, shot list per platform, talking points, guardrails, CTAs, and disclosure notes. Runs fully on free CPU tiers with open models.

## Local quickstart
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud (free)
1. Push these files to a **public GitHub repo**.
2. Go to https://share.streamlit.io/ → **New app** → select repo/branch → set `app.py` as the main file.
3. (Optional) In Advanced settings → **Secrets**, set `MODEL_ID = google/flan-t5-small` for faster cold starts.
4. **Deploy**.

## Notes
- Default model uses CPU. If you have more RAM, you can try `google/flan-t5-base` for richer output.
- Keep `max_new_tokens` reasonable to avoid timeouts on free tiers.
- DOCX export is included.
