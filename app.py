import os
import asyncio
import streamlit as st
from dotenv import load_dotenv
from core.swarm import Swarm

# Load environment variables
load_dotenv()

st.set_page_config(page_title="Deep Research Swarm", page_icon="🤖", layout="wide")

st.title("🤖 Dynamic Agent Swarm UI")
st.markdown("Enter a complex task and watch the Coordinator spawn dynamic subagents to solve it.")

# Check API Key
if not os.environ.get("GOOGLE_API_KEY"):
    st.error("⚠️ GOOGLE_API_KEY is not set in the environment or `.env` file.")
    st.stop()

# Initialize session state for UI logs
if "logs" not in st.session_state:
    st.session_state.logs = []
if "final_report" not in st.session_state:
    st.session_state.final_report = ""

def ui_callback(message: str, stage: str, data=None):
    """Callback function passed to the async Swarm to update the UI stream."""
    st.session_state.logs.append({"message": message, "stage": stage, "data": data})

user_topic = st.text_input("What would you like the Swarm to research?", placeholder="e.g., Analyze the future of solid-state batteries in EVs")

if st.button("Launch Swarm", type="primary"):
    if not user_topic:
        st.warning("Please enter a topic.")
    else:
        st.session_state.logs = []
        st.session_state.final_report = ""
        
        # Create a placeholder to display real-time logs
        log_container = st.container()
        
        # Run the async swarm in Streamlit
        async def run_swarm():
            swarm = Swarm()
            final = await swarm.execute(user_topic, status_callback=ui_callback)
            return final

        with st.spinner("Swarm is active..."):
            # Because Streamlit runs synchronously, we use asyncio.run to execute our async swarm
            try:
                final_output = asyncio.run(run_swarm())
                st.session_state.final_report = final_output
            except Exception as e:
                st.error(f"Swarm Error: {e}")

# Render the logs visually
if st.session_state.logs:
    st.markdown("### 📡 Swarm Activity Feed")
    
    # We will use Streamlit expanders and success boxes to make it look professional
    for log in st.session_state.logs:
        if log["stage"] == "coordinator":
            st.info(f"🧠 {log['message']}")
            
        elif log["stage"] == "plan":
            st.success(f"📋 {log['message']}")
            with st.expander("View Coordinator's Plan"):
                st.json(log["data"])
                
        elif log["stage"] == "execution":
            st.warning(f"🚀 {log['message']}")
            
        elif log["stage"] == "agent_start":
            st.text(f"⏳ {log['message']}")
            
        elif log["stage"] == "agent_done":
            agent_name = log["data"]["name"]
            with st.expander(f"✅ {agent_name} Finished", expanded=False):
                st.markdown(f"**Task:** {log['data']['task']}")
                st.markdown("**Output:**")
                st.markdown(log["data"]["result"])
                
        elif log["stage"] == "synthesizer":
            st.info(f"🧩 {log['message']}")
            
        elif log["stage"] == "done":
            st.balloons()

# Render Final Report
if st.session_state.final_report:
    st.markdown("---")
    st.markdown("## 📄 Final Synthesized Report")
    st.markdown(st.session_state.final_report)
    
    # Offer download
    st.download_button(
        label="Download Report as Markdown",
        data=st.session_state.final_report,
        file_name="swarm_report.md",
        mime="text/markdown"
    )
