import json
import os
import requests
import streamlit as st

from prompts import build_gemma_prompt
from lm_client import generate_cad_json
from validator import validate_json
from template_builder import build_fallback_template
from cad_generator import generate_dxf

QUESTIONS = [
    "What is the plot width in feet?",
    "What is the plot height in feet?",
    "How many floors or type of house?",
    "How many bedrooms do you need?",
    "How many bathrooms do you need?",
    "Do you need a lift?",
    "Do you need a staircase?",
    "Do you need a living room?",
    "Do you need a dining area?",
    "Do you need an open or closed kitchen?",
    "Do you need a balcony or sitout?",
    "Do you need parking?",
    "Should bedrooms be private?",
    "Do you want wardrobes in bedrooms?",
    "Do you want beds in bedrooms?",
    "Do you want sofa, center table, and TV unit?",
    "Do you need kitchen counter, stove, and sink?",
    "Should bathrooms include toilet, washbasin, and shower?",
    "How many windows should bedrooms have?",
    "Should bathrooms have ventilation?",
    "Preferred main entrance direction?",
    "Preferred style?",
    "Any Vastu preference?",
    "Any special client requirement?",
    "Should this generate AutoCAD DXF now?"
]

STATIC_ANSWERS = [
    "40 feet",
    "60 feet",
    "Duplex house / premium residential concept",
    "4 bedrooms",
    "2 bathrooms",
    "Yes, include one lift",
    "Yes, include staircase",
    "Yes, large living room at front",
    "Yes, dining area near kitchen",
    "Closed kitchen",
    "Yes, balcony / sitout at back",
    "No parking in this demo plan",
    "Yes, bedrooms should be away from entrance",
    "Yes",
    "Yes",
    "Yes",
    "Yes",
    "Yes",
    "At least one per bedroom",
    "Yes",
    "South/front entrance",
    "Modern simple premium",
    "No strict Vastu for now",
    "Make it clean, symmetrical, and client-demo ready",
    "Yes"
]

st.set_page_config(page_title="AI Interior CAD Generator", layout="wide", page_icon="🏗️")

st.markdown("""
<style>
.stApp {background: #0f172a;}
.block-container {padding-top: 2rem;}
h1,h2,h3,p,span,label {color: #e5e7eb !important;}
.card {
    background: #111827;
    border: 1px solid #334155;
    border-radius: 18px;
    padding: 20px;
    margin-bottom: 14px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.25);
}
.bot {
    background:#1e293b;
    border-left:4px solid #38bdf8;
    padding:12px;
    border-radius:12px;
    margin:8px 0;
}
.user {
    background:#172554;
    border-left:4px solid #818cf8;
    padding:12px;
    border-radius:12px;
    margin:8px 0;
}
.small {font-size: 0.9rem; color:#94a3b8 !important;}
</style>
""", unsafe_allow_html=True)

def ensure_state():
    if "answers" not in st.session_state:
        st.session_state.answers = [
            {"question": q, "answer": a}
            for q, a in zip(QUESTIONS, STATIC_ANSWERS)
        ]
    if "final_json" not in st.session_state:
        st.session_state.final_json = None
    if "dxf_path" not in st.session_state:
        st.session_state.dxf_path = None
    if "used_source" not in st.session_state:
        st.session_state.used_source = None

def lm_status():
    try:
        r = requests.get("http://localhost:1234/v1/models", timeout=2)
        return r.status_code == 200
    except Exception:
        return False

def generate():
    os.makedirs("outputs", exist_ok=True)

    system_prompt, user_prompt = build_gemma_prompt(st.session_state.answers)
    cad_json, err = generate_cad_json(system_prompt, user_prompt)

    source = "LM Studio / Gemma"
    if err or not cad_json:
        cad_json = build_fallback_template(st.session_state.answers)
        source = "Deterministic template fallback"

    valid, msg = validate_json(cad_json)
    if not valid:
        cad_json = build_fallback_template(st.session_state.answers)
        source = f"Fallback after validation repair: {msg}"

    # In this static demo, prefer template because it is more reliable than 4B LLM coordinates.
    # Comment these two lines later if you want to force Gemma output.
    cad_json = build_fallback_template(st.session_state.answers)
    source = "Static professional duplex template"

    json_path = "outputs/plan.json"
    dxf_path = "outputs/house_plan.dxf"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(cad_json, f, indent=2)

    generate_dxf(cad_json, dxf_path)

    st.session_state.final_json = cad_json
    st.session_state.dxf_path = dxf_path
    st.session_state.used_source = source

ensure_state()

st.title("🏗️ AI Interior CAD Generator")
st.markdown("Generate editable AutoCAD DXF plans from structured architectural requirements.")

left, right = st.columns([1.2, 0.8])

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("💬 Static Requirement Chat")
    st.markdown('<p class="small">For this version, answers are placeholders for a duplex house: 4 bedrooms, 2 bathrooms, lift, staircase, kitchen, living, dining, and balcony.</p>', unsafe_allow_html=True)

    for item in st.session_state.answers:
        st.markdown(f'<div class="bot"><b>AI:</b> {item["question"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="user"><b>User:</b> {item["answer"]}</div>', unsafe_allow_html=True)

    if st.button("🚀 Generate Perfect 2D CAD", type="primary", use_container_width=True):
        with st.spinner("Generating JSON and DXF..."):
            generate()
            st.success("Generated successfully.")
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🔌 System Status")
    if lm_status():
        st.success("LM Studio connected")
    else:
        st.warning("LM Studio not connected. Template fallback will still work.")

    if st.session_state.used_source:
        st.info(f"Used source: {st.session_state.used_source}")

    if st.button("🔄 Reset", use_container_width=True):
        st.session_state.final_json = None
        st.session_state.dxf_path = None
        st.session_state.used_source = None
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.final_json:
    c1, c2 = st.columns([1,1])

    with c1:
        st.subheader("📄 Final CAD JSON")
        st.json(st.session_state.final_json)

        with open("outputs/plan.json", "rb") as f:
            st.download_button("⬇️ Download JSON", f, file_name="plan.json", mime="application/json", use_container_width=True)

    with c2:
        st.subheader("📐 AutoCAD DXF")
        st.success("DXF file ready. Open it in AutoCAD.")
        with open(st.session_state.dxf_path, "rb") as f:
            st.download_button("⬇️ Download DXF", f, file_name="house_plan.dxf", mime="application/dxf", use_container_width=True)
