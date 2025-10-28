import streamlit as st
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from docx import Document
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="Influencer / UGC Brief Generator", page_icon="🎬", layout="centered")

with st.sidebar:
    st.header("⚙️ Settings")
    model_id = st.text_input("Hugging Face model", value=st.secrets.get("MODEL_ID", "google/flan-t5-small"))
    max_new_tokens = st.slider("Max new tokens", 128, 800, 500, 8)
    temperature = st.slider("Temperature", 0.0, 1.5, 0.7, 0.05)
    top_p = st.slider("Top-p", 0.1, 1.0, 0.9, 0.05)
    st.caption("Tip: flan-t5-small starts quickly on free CPU hosts.")

@st.cache_resource(show_spinner=True)
def load_model(mid: str):
    tok = AutoTokenizer.from_pretrained(mid)
    mdl = AutoModelForSeq2SeqLM.from_pretrained(mid)
    return tok, mdl

try:
    tok, model = load_model(model_id)
    model_loaded = True
except Exception as e:
    st.error(f"Failed to load model '{model_id}'. Try 'google/flan-t5-small'.\n\n{e}")
    model_loaded = False

st.title("🎬 Influencer / UGC Brief Generator")
st.write("Create a structured creator brief (hooks, shot list, talking points, do/don'ts, CTA, disclosure) from your campaign inputs.")

col1, col2 = st.columns(2)
with col1:
    goal = st.text_area("Campaign goal & KPI", height=110)
    product = st.text_area("Product & key USPs", height=110)
with col2:
    audience = st.text_area("Audience & platforms", height=110)
    compliance = st.text_area("Compliance / legal notes (optional)", height=110)

platforms = st.multiselect("Platforms", ["TikTok","Instagram Reels","YouTube Shorts","Instagram Stories","LinkedIn Video"], default=["TikTok","Instagram Reels"])
length = st.selectbox("Video length target", ["15s","30s","45s","60s"], index=1)
deliverables = st.text_input("Deliverables", value="2x short-form videos + 3x story frames + raw footage")
brand_voice = st.text_area("Brand voice (optional)")

if st.button("Generate Brief") and model_loaded:
    prompt = f"""You are a senior UGC creative strategist. Write a concise, production-ready creator brief.

Include sections:
1) Overview (goal, product, audience)
2) Creative angle (core message + 2–3 hooks)
3) Shot list for {', '.join(platforms)} (target length {length}) — list each shot with framing, action, VO/text, and B-roll ideas
4) Talking points (bullet list of specifics, not fluffy adjectives)
5) Do / Don't (brand guardrails)
6) CTA options
7) Disclosure / compliance notes

Constraints:
- Tone: {brand_voice or "Friendly, clear, benefit-focused."}
- Keep it skimmable. Use bullets.
- Avoid unsubstantiated claims.

Campaign:
Goal & KPI: {goal}
Product & USPs: {product}
Audience & Platforms: {audience}
Deliverables: {deliverables}
Compliance: {compliance}
"""
    inputs = tok(prompt, return_tensors="pt", truncation=True)
    outputs = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=True, temperature=temperature, top_p=top_p, pad_token_id=tok.eos_token_id)
    text = tok.decode(outputs[0], skip_special_tokens=True)

    st.subheader("Brief")
    st.markdown(text)

    doc = Document()
    for para in text.split("\n"):
        if para.strip():
            doc.add_paragraph(para.strip())
    buf = BytesIO()
    doc.save(buf); buf.seek(0)
    fname = f"influencer_brief_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
    st.download_button("⬇️ Download DOCX", data=buf, file_name=fname, mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

st.markdown("---")
st.caption("Runs on CPU-only. For faster cold starts, use 'google/flan-t5-small'.")
