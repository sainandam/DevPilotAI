import streamlit as st

from planner.schema import Workflow


def render_workflow(workflow: Workflow):
    st.subheader("📋 Planned Workflow Phases")
    for phase in workflow.phases:
        with st.expander(f"Phase {phase.phase_number}: {phase.name}", expanded=phase.phase_number <= 2):
            st.markdown(f"<div style='color:#a5b1c2; margin-bottom:10px; font-size:14px; font-family: \"Outfit\", sans-serif;'>{phase.description}</div>", unsafe_allow_html=True)

            for step in phase.steps:
                conf_color = "#2ecc71" if step.confidence >= 80 else ("#f1c40f" if step.confidence >= 50 else "#e74c3c")
                step_html = f"""
                <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); padding: 12px; border-radius: 8px; margin-bottom: 8px; font-family: 'Outfit', sans-serif;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <strong style="color: #ffffff; font-size: 14.5px;">{step.name}</strong>
                        <span style="font-size: 11px; padding: 2px 6px; border-radius: 4px; background: rgba(9, 132, 227, 0.2); color: #0984e3; border: 1px solid rgba(9,132,227,0.3); text-transform: uppercase; font-weight: 600;">{step.tool}</span>
                    </div>
                    <div style="font-size: 13px; color: #dfe6e9; margin-bottom: 4px;">{step.action}</div>
                    <div style="display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; color: #636e72;">
                        <span>Reason: {step.reason}</span>
                        <span style="color: {conf_color}; font-weight: 500;">Confidence: {step.confidence}%</span>
                    </div>
                </div>
                """
                st.markdown(step_html, unsafe_allow_html=True)
                if step.command:
                    st.code(step.command, language="powershell")
