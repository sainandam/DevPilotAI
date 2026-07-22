import os
from pathlib import Path
import streamlit as st

from ui.progress_view import render_progress
from ui.report_view import render_report
from ui.sidebar import render_sidebar
from ui.terminal_view import render_terminal
from ui.thinking_view import render_thinking
from ui.workflow_view import render_workflow
from workflows.workflow_runner import WorkflowRunner

st.set_page_config(
    page_title="DevPilot AI - Autonomous Desktop Engineer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS stylesheet
css_path = Path(__file__).parent / "assets" / "styles.css"
if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

#render sidebar and get user selections
# Render sidebar
execution_mode, agent_mode = render_sidebar()

# Recreate runner if execution mode changes
if (
    "runner" not in st.session_state
    or st.session_state.get("execution_mode") != execution_mode
):

    st.session_state.runner = WorkflowRunner(
        execution_mode=execution_mode
    )

    st.session_state.execution_mode = execution_mode

if "state" not in st.session_state:
    st.session_state.state = None


# Header Section
st.markdown("""
<div style="text-align: center; padding: 20px 0; margin-bottom: 20px;">
    <h1 style="font-size: 40px; font-weight: 700; margin-bottom: 5px; background: linear-gradient(135deg, #0984e3 0%, #00cec9 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🤖 DevPilot AI</h1>
    <p style="font-size: 16px; color: #b2bec3;">Autonomous Desktop Engineer &bull; Analyze &rarr; Research &rarr; Plan &rarr; Execute &rarr; Verify &rarr; Recover &rarr; Report</p>
</div>
""", unsafe_allow_html=True)

request = st.text_area(
    "What software setup task do you want to run?",
    placeholder="E.g. Install Git, Setup Java Backend Environment, Configure Node.js LTS...",
    height=80
)

execute_btn = st.button(
    "🚀 Start DevPilot AI",
    use_container_width=True,
    type="primary"
)


if execute_btn:

    if not request.strip():

        st.warning("Please enter a task.")

    else:

        try:

            with st.spinner("🤖 DevPilot AI is working..."):

                st.session_state.state = (
                    st.session_state.runner.plan(
                        request.strip()
                    )
                )

                st.session_state.state = (
                    st.session_state.runner.execute()
                )

            st.success("✅ Task completed.")

        except Exception as e:

            st.error(f"❌ {e}")


state = st.session_state.state

# Requirement Analysis and Research Results cards hidden for workflow-focused UI

# Dashboard Columns
left, right = st.columns([1, 1])

with left:
    if state and state.workflow:
        render_workflow(state.workflow)
    render_thinking()

with right:
    if state:
        render_progress(state)
    if state and state.command_results:
        render_terminal(state.command_results)
    if state and state.report:
        render_report(state.report)
        
        # Report download option
        try:
            html_files = sorted(Path("reports/html").glob("*.html"))
            if html_files:
                latest_report = html_files[-1]
                with open(latest_report, "r", encoding="utf-8") as f:
                    html_data = f.read()
                
                st.download_button(
                    label="📥 Download HTML Report",
                    data=html_data,
                    file_name=latest_report.name,
                    mime="text/html",
                    use_container_width=True
                )
        except Exception as e:
            st.caption(f"HTML report download unavailable: {e}")
