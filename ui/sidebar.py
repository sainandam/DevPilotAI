import streamlit as st


def render_sidebar():

    st.sidebar.title("🤖 DevPilot AI")
    st.sidebar.caption("Autonomous Desktop Engineer v1.0")

    st.sidebar.divider()

    # ------------------------
    # Execution Mode
    # ------------------------

    execution_mode = st.sidebar.radio(
        "💻 Execution Mode",
        [
            "Background (Recommended)",
            "Visible Terminal (Demo)"
        ],
        index=0,
    )

    st.sidebar.divider()

    # ------------------------
    # Agent Mode
    # ------------------------

    agent_mode = st.sidebar.radio(
        "🧠 Agent Mode",
        [
            "Safe",
            "Smart",
            "Autonomous"
        ],
        index=1,
    )

    st.sidebar.divider()

    st.sidebar.subheader("🛠 Agent Pipeline")

    stages = [
        "Requirement Analyzer",
        "Research Agent",
        "Workflow Planner",
        "Desktop Agent",
        "Verification Engine",
        "Recovery Engine",
        "Report Generator",
    ]

    for stage in stages:
        st.sidebar.success(stage)

    if execution_mode.startswith("Background"):
        mode = "background"
    else:
        mode = "visible"

    return mode, agent_mode