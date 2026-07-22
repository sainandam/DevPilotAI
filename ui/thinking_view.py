import streamlit as st

from memory.memory import get_memory


def render_thinking():
    st.subheader("🧠 AI Process & Thoughts")
    thoughts = get_memory().session.get_thoughts()
    if not thoughts:
        st.info("Waiting for agent activity...")
        return

    html_content = ""
    for thought in thoughts:
        status = thought.get("status", "done")
        color = {"done": "#2ecc71", "running": "#0984e3", "error": "#e74c3c", "pending": "#f1c40f"}.get(status, "#95a5a6")
        icon = {"done": "✔", "running": "🔄", "error": "❌", "pending": "⏳"}.get(status, "•")
        msg = thought['message']
        html_content += f"""
        <div style="display: flex; align-items: center; margin-bottom: 8px; font-size: 14.5px; font-family: 'Outfit', sans-serif;">
            <span style="color: {color}; font-size: 16px; margin-right: 10px; font-weight: bold; width: 20px; display: inline-block; text-align: center;">{icon}</span>
            <span style="color: #dfe6e9;">{msg}</span>
        </div>
        """
    st.markdown(f"<div class='agent-card'>{html_content}</div>", unsafe_allow_html=True)
