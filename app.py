import streamlit as st
from agents.requirement_analyst import collect_requirements
from pipeline import run_pipeline

st.set_page_config(
    page_title="AI Floor Plan Generator",
    page_icon="🏗️",
    layout="centered"
)

st.title("🏗️ AI Floor Plan Generator")
st.caption("Describe your house and AI will generate a professional AutoCAD floor plan.")


def init_state():
    defaults = {
        "messages":     [],
        "phase":        "chatting",
        "requirements": None,
        "result":       None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()

# ── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Status")
    st.markdown(f"**Phase:** {st.session_state.phase.title()}")

    if st.session_state.phase == "done" and st.session_state.result:
        issues = st.session_state.result.get("issues", [])
        rooms  = st.session_state.result["layout"]["rooms"]
        furn   = st.session_state.result["layout"]["furniture"]
        st.markdown(f"**Rooms:** {len(rooms)}")
        st.markdown(f"**Furniture:** {len(furn)}")
        if issues:
            with st.expander(f"⚠️ {len(issues)} issue(s) auto-fixed"):
                for i in issues:
                    st.caption(i)

    st.divider()
    if st.button("🔄 Start Over", use_container_width=True):
        for k in ["messages", "phase", "requirements", "result"]:
            st.session_state.pop(k, None)
        st.rerun()


# ── CHAT PHASE ───────────────────────────────────────────────────────────────
if st.session_state.phase == "chatting":

    # Greeting (only once)
    if not st.session_state.messages:
        with st.chat_message("assistant"):
            st.write(
                "Hi! I'm your AI floor plan designer. "
                "Tell me about the house you want — plot size, rooms, style, "
                "anything you have in mind."
            )

    # Render conversation history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    st.caption("💡 Tip: mention plot size, number of rooms, and style to get started.")

    user_input = st.chat_input("Describe your house...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply, requirements = collect_requirements(st.session_state.messages)
                except Exception as e:
                    st.error(f"AI error: {e}. Check your GROQ_API_KEY in .env")
                    st.stop()

            if requirements:
                confirmation = (reply or "Got it! I have everything I need.") + \
                               "\n\n⚙️ Generating your floor plan now..."
                st.write(confirmation)
                st.session_state.messages.append({
                    "role": "assistant", "content": confirmation
                })
                st.session_state.requirements = requirements
                st.session_state.phase = "generating"
                st.rerun()
            else:
                st.write(reply)
                st.session_state.messages.append({
                    "role": "assistant", "content": reply
                })


# ── GENERATING PHASE ─────────────────────────────────────────────────────────
elif st.session_state.phase == "generating":
    st.info("Running multi-agent pipeline...")
    status_box = st.empty()

    def update_status(msg):
        status_box.info(msg)

    try:
        result = run_pipeline(st.session_state.requirements, update_status)
        st.session_state.result = result
        st.session_state.phase  = "done"
        st.rerun()
    except Exception as e:
        st.error(f"Pipeline error: {e}")
        if st.button("← Go Back"):
            st.session_state.phase = "chatting"
            st.rerun()


# ── DONE PHASE ────────────────────────────────────────────────────────────────
elif st.session_state.phase == "done":
    result = st.session_state.result
    st.success("✅ Your floor plan is ready!")

    # Primary download — DWG if available, else DXF
    if result.get("dwg_path"):
        with open(result["dwg_path"], "rb") as f:
            st.download_button(
                "⬇️ Download Floor Plan (.dwg)",
                f,
                file_name="floor_plan.dwg",
                mime="application/octet-stream",
                use_container_width=True,
                type="primary"
            )
    else:
        with open(result["dxf_path"], "rb") as f:
            st.download_button(
                "⬇️ Download Floor Plan (.dxf)",
                f,
                file_name="floor_plan.dxf",
                mime="application/dxf",
                use_container_width=True,
                type="primary"
            )
        if result.get("dwg_error"):
            st.caption(
                f"💡 DWG unavailable: {result['dwg_error']}"
            )

    st.divider()

    # Architecture summary
    with st.expander("🏛️ Architectural Plan"):
        arch = result.get("arch_plan", {})
        st.markdown(f"**Strategy:** {arch.get('layout_strategy', 'N/A')}")
        st.markdown(f"**Entrance:** {arch.get('entrance_side', 'N/A').title()}")
        for room in arch.get("rooms", []):
            st.caption(
                f"**{room['name']}** → {room.get('preferred_position','?')} "
                f"| min {room.get('min_width','?')}x{room.get('min_height','?')}ft"
            )

    with st.expander("📋 Room Layout"):
        for room in result["layout"]["rooms"]:
            st.caption(
                f"**{room['name']}**: "
                f"({room['x']}, {room['y']}) "
                f"{room['width']}x{room['height']} ft"
            )
