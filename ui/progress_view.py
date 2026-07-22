import streamlit as st

from workflows.workflow_state import PhaseStatus, WorkflowState


STATUS_ICON = {
    PhaseStatus.PENDING: "⏳",
    PhaseStatus.RUNNING: "🔄",
    PhaseStatus.DONE: "✅",
    PhaseStatus.FAILED: "❌",
    PhaseStatus.SKIPPED: "⏭️",
}


def render_progress(state: WorkflowState):
    st.subheader("📈 Progress Timeline")
    if not state.phase_statuses:
        st.info("No phases planned yet.")
        return

    html_content = ""
    for phase_name, status in state.phase_statuses.items():
        status_val = status.value if hasattr(status, 'value') else str(status)
        status_class = status_val.lower()

        html_content += f"""
        <div class="timeline-item {status_class}">
            <div class="timeline-circle"></div>
            <div style="font-size: 14.5px; font-family: 'Outfit', sans-serif; margin-left: 10px;">
                <strong style="color: #ffffff;">{phase_name}</strong>
                <span style="color: #636e72; margin-left: 10px;">({status_val.upper()})</span>
            </div>
        </div>
        """
    st.markdown(f"<div class='agent-card'>{html_content}</div>", unsafe_allow_html=True)
