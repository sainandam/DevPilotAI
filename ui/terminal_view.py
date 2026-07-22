import streamlit as st

from planner.schema import CommandResult


def render_terminal(results: list[CommandResult]):
    st.subheader("💻 Live Terminal Output")
    if not results:
        st.info("No commands executed yet.")
        return

    for i, result in enumerate(results, 1):
        with st.expander(f"[{result.tool.upper()}] {result.command[:60]}...", expanded=i == len(results)):
            terminal_header_html = f"""
            <div class="terminal-header">
                <div class="terminal-dots">
                    <span class="terminal-dot red"></span>
                    <span class="terminal-dot yellow"></span>
                    <span class="terminal-dot green"></span>
                </div>
                <div>{result.tool.upper()} - {result.duration_seconds:.2f}s</div>
            </div>
            """
            st.markdown(terminal_header_html, unsafe_allow_html=True)

            output_content = ""
            if result.stdout:
                output_content += f"STDOUT:\n{result.stdout.strip()}\n"
            if result.stderr:
                output_content += f"STDERR:\n{result.stderr.strip()}\n"
            if not output_content:
                output_content = "(no output)\n"

            st.markdown(f'<pre class="terminal-container">{output_content}</pre>', unsafe_allow_html=True)
