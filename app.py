import streamlit as st
import json
import os
import requests
from prompts import build_gemma_prompt
from lm_client import generate_cad_json
from validator import validate_json
from template_builder import build_fallback_template
from cad_generator import generate_dxf

QUESTIONS = [
    "What is the plot width in feet?",
    "What is the plot height in feet?",
    "How many bedrooms do you need?",
    "How many bathrooms do you need?",
    "Should bathrooms be attached, common, or both?",
    "Do you need a living room / hall?",
    "What should be the approximate living room size?",
    "Do you need an open kitchen or closed kitchen?",
    "What should be the approximate kitchen size?",
    "Do you need a dining area?",
    "Do you need a balcony?",
    "Do you need a utility/wash area?",
    "Do you need a pooja room?",
    "Do you need parking space?",
    "What is the preferred main entrance direction?",
    "Should bedrooms be placed privately away from entrance?",
    "Do you want wardrobes in bedrooms?",
    "Do you want beds placed in bedrooms?",
    "Do you want sofa, center table, and TV unit in living room?",
    "Do you need kitchen counter, stove, and sink?",
    "How many windows should each bedroom have?",
    "Should bathrooms have ventilation windows?",
    "What design style do you prefer: simple, modern, luxury, compact?",
    "Any Vastu preference?",
    "Any special instructions?"
]

st.set_page_config(page_title="AI Interior CAD Generator", layout="wide", page_icon="🏗️")

# Custom CSS for a professional look
st.markdown("""
<style>
    .reportview-container {
        background: #fafafa;
    }
    .sidebar .sidebar-content {
        background: #f0f2f6;
    }
    .chat-card {
        padding: 1.5rem;
        border-radius: 0.5rem;
        background-color: #ffffff;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-bottom: 1rem;
    }
    .user-bubble {
        background-color: #e0f2fe;
        color: #0369a1;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        border-left: 4px solid #0284c7;
    }
    .bot-bubble {
        background-color: #f1f5f9;
        color: #334155;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        border-left: 4px solid #64748b;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🏗️ AI Interior CAD Generator")
    st.markdown("##### Generate editable AutoCAD 2D floor plans from design requirements")
    st.markdown("---")

    if "current_q" not in st.session_state:
        st.session_state.current_q = len(QUESTIONS)
    if "answers" not in st.session_state:
        st.session_state.answers = [
            {"question": QUESTIONS[0], "answer": "40 feet"},
            {"question": QUESTIONS[1], "answer": "60 feet"}
        ] + [{"question": q, "answer": "Default placeholder"} for q in QUESTIONS[2:]]
    if "final_json" not in st.session_state:
        st.session_state.final_json = None
    if "dxf_path" not in st.session_state:
        st.session_state.dxf_path = None
    
    # Sidebar
    st.sidebar.header("📊 Project Status")
    progress = st.session_state.current_q / len(QUESTIONS)
    st.sidebar.progress(progress)
    st.sidebar.write(f"**Question:** {min(st.session_state.current_q + 1, len(QUESTIONS))} of {len(QUESTIONS)}")
    st.sidebar.markdown("---")
    
    st.sidebar.header("🔌 LM Studio Status")
    try:
        resp = requests.get("http://localhost:1234/v1/models", timeout=2)
        if resp.status_code == 200:
            st.sidebar.success("🟢 Connected")
        else:
            st.sidebar.warning("🟡 API returned error")
    except:
        st.sidebar.error("🔴 Not Running (localhost:1234)")
        
    st.sidebar.markdown("---")
    
    if st.sidebar.button("🔄 Reset Project", use_container_width=True):
        st.session_state.current_q = len(QUESTIONS)
        st.session_state.answers = [
            {"question": QUESTIONS[0], "answer": "40 feet"},
            {"question": QUESTIONS[1], "answer": "60 feet"}
        ] + [{"question": q, "answer": "Default placeholder"} for q in QUESTIONS[2:]]
        st.session_state.final_json = None
        st.session_state.dxf_path = None
        st.rerun()

    # Main Area
    if st.session_state.current_q < len(QUESTIONS):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Architectural Requirements")
            
            # Display chat history
            for ans in st.session_state.answers:
                st.markdown(f'<div class="bot-bubble">🤖 <b>Q:</b> {ans["question"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="user-bubble">👤 <b>A:</b> {ans["answer"]}</div>', unsafe_allow_html=True)

            current_question = QUESTIONS[st.session_state.current_q]
            st.markdown(f'<div class="bot-bubble">🤖 <b>Q:</b> {current_question}</div>', unsafe_allow_html=True)
                
            with st.form("answer_form", clear_on_submit=True):
                user_input = st.text_input("Your Answer:", placeholder="Type your answer here...")
                submitted = st.form_submit_button("Submit & Next ➡️", use_container_width=True)
                if submitted and user_input:
                    st.session_state.answers.append({
                        "question": current_question,
                        "answer": user_input
                    })
                    st.session_state.current_q += 1
                    st.rerun()
                    
        with col2:
            st.info("💡 **Tip:** Be as descriptive as possible to get the best CAD layout.")
    else:
        st.subheader("✅ All requirements collected!")
        
        if st.session_state.final_json is None:
            st.info("Click the button below to generate your AutoCAD file using LM Studio.")
            if st.button("🚀 Generate CAD", type="primary", use_container_width=True):
                with st.spinner("Generating architectural layout... this may take a moment."):
                    system_prompt, user_prompt = build_gemma_prompt(st.session_state.answers)
                    
                    cad_json, error = generate_cad_json(system_prompt, user_prompt)
                    used_fallback = False
                    
                    if error or not cad_json:
                        st.warning(f"LM Studio Error: {error}. Using template fallback.")
                        cad_json = build_fallback_template(st.session_state.answers)
                        used_fallback = True
                    else:
                        is_valid, val_error = validate_json(cad_json)
                        if not is_valid:
                            st.warning(f"JSON Validation failed: {val_error}. Using template fallback.")
                            cad_json = build_fallback_template(st.session_state.answers)
                            used_fallback = True
                            
                    st.session_state.final_json = cad_json
                    
                    os.makedirs("outputs", exist_ok=True)
                    json_path = os.path.join("outputs", "plan.json")
                    with open(json_path, "w") as f:
                        json.dump(cad_json, f, indent=2)
                        
                    dxf_path = os.path.join("outputs", "house_plan.dxf")
                    generate_dxf(cad_json, dxf_path)
                    st.session_state.dxf_path = dxf_path
                    
                    if not used_fallback:
                        st.success("🎉 Successfully generated layout from LM Studio!")
                    else:
                        st.success("🎉 Successfully generated layout using default template!")
                    st.rerun()
        
        if st.session_state.final_json is not None:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.subheader("📄 JSON Preview")
                with st.container(height=400):
                    st.json(st.session_state.final_json)
                
                with open("outputs/plan.json", "rb") as f:
                    st.download_button(
                        label="⬇️ Download JSON",
                        data=f,
                        file_name="plan.json",
                        mime="application/json",
                        use_container_width=True
                    )
            
            with col2:
                st.subheader("📐 AutoCAD Output")
                st.info("The DXF file is ready. You can open it in AutoCAD, LibreCAD, or any DXF viewer.")
                
                with open(st.session_state.dxf_path, "rb") as f:
                    st.download_button(
                        label="⬇️ Download DXF",
                        data=f,
                        file_name="house_plan.dxf",
                        mime="application/dxf",
                        type="primary",
                        use_container_width=True
                    )

if __name__ == "__main__":
    main()
