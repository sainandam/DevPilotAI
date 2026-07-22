import streamlit as st

from planner.schema import WorkflowReport


def render_report(report: WorkflowReport):
    st.subheader("📄 Execution Summary Report")

    status_color = "#2ecc71" if report.status == "Success" else ("#f1c40f" if report.status == "Partial" else "#e74c3c")

    stats_html = f"""
    <div class="agent-card">
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 20px;">
            <div class="metric-box">
                <div style="font-size: 12px; color: #636e72; text-transform: uppercase; font-weight: 500;">Status</div>
                <div style="font-size: 22px; font-weight: 700; color: {status_color};">{report.status}</div>
            </div>
            <div class="metric-box">
                <div style="font-size: 12px; color: #636e72; text-transform: uppercase; font-weight: 500;">Duration</div>
                <div style="font-size: 22px; font-weight: 700; color: #00cec9;">{report.duration}</div>
            </div>
            <div class="metric-box">
                <div style="font-size: 12px; color: #636e72; text-transform: uppercase; font-weight: 500;">Commands</div>
                <div style="font-size: 22px; font-weight: 700; color: #0984e3;">{report.commands_executed}</div>
            </div>
        </div>
        <div style="font-size: 14.5px; color: #dfe6e9; font-family: 'Outfit', sans-serif;">
            <div style="margin-bottom: 8px;"><strong>Goal:</strong> {report.request}</div>
            <div><strong>Summary:</strong> {report.summary}</div>
        </div>
    </div>
    """
    st.markdown(stats_html, unsafe_allow_html=True)

    if report.recovered:
        st.success("✨ Resilient Recovery Engine auto-recovered failing step(s) during execution!")
    if report.warnings:
        for warn in report.warnings:
            st.warning(f"⚠️ {warn}")

    if report.verified:
        st.write("### 🔍 Verification Details")
        verif_html = ""
        for v in report.verified:
            v_color = "#2ecc71" if v.passed else "#e74c3c"
            v_icon = "✅" if v.passed else "❌"
            verif_html += f"""
            <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; border-bottom: 1px solid rgba(255,255,255,0.05); font-family: 'Outfit', sans-serif;">
                <div>
                    <div>
                        <span style="margin-right: 8px;">{v_icon}</span>
                        <strong style="color: #ffffff;">{v.check_name}</strong>
                    </div>
                    <div style="font-size: 12px; color: #636e72; margin-left: 22px;">Command: <code>{v.command}</code></div>
                </div>
                <div style="color: {v_color}; font-weight: 600; font-size: 14px;">{v.message}</div>
            </div>
            """
        st.markdown(f"<div class='agent-card'>{verif_html}</div>", unsafe_allow_html=True)
