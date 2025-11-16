import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from core.agent import TalentMatchingAgent
from config.settings import settings
from streamlit_app.components.sidebar import Sidebar
from streamlit_app.components.input_form import InputForm
from streamlit_app.components.results_display import ResultsDisplay

# Page configuration
st.set_page_config(
    page_title="Talent Matching Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stProgress > div > div > div > div {
        background-color: #4CAF50;
    }
    .badge {
        display: inline-block;
        padding: 0.25em 0.6em;
        font-size: 0.875em;
        font-weight: 500;
        line-height: 1;
        color: #fff;
        background-color: #4CAF50;
        border-radius: 0.25rem;
        margin: 0.2em;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'matches' not in st.session_state:
        st.session_state.matches = None
    if 'result' not in st.session_state:
        st.session_state.result = None

def main():
    """Main application logic"""
    
    # Initialize session state
    initialize_session_state()
    
    # Render sidebar
    Sidebar.render()
    Sidebar.render_help()
    
    # Main content
    st.title("🎯 AI-Powered Talent Matching Agent")
    st.markdown("Match the perfect candidates to your project requirements using advanced AI")
    
    # Check API keys
    try:
        settings.validate()
    except ValueError as e:
        st.error(f"❌ Configuration Error: {e}")
        st.info("Please add your API keys to the .env file")
        st.stop()
    
    # Create tabs for input and results
    tab1, tab2 = st.tabs(["📝 Input & Matching", "📊 Results"])
    
    with tab1:
        st.markdown("### Step 1: Provide Project Requirements")
        
        # SRS Input
        srs = InputForm.render_srs_input()
        
        st.markdown("---")
        st.markdown("### Step 2: Load Candidate Data")
        
        # User data input
        user_data = InputForm.render_user_data_input()
        
        st.markdown("---")
        st.markdown("### Step 3: Configure Matching")
        
        # Matching options
        options = InputForm.render_matching_options()
        
        st.markdown("---")
        
        # Match button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            match_button = st.button(
                "🚀 Find Matching Candidates",
                type="primary",
                use_container_width=True
            )
        
        # Process matching
        if match_button:
            if not srs:
                st.error("❌ Please provide an SRS")
            elif not user_data:
                st.error("❌ Please provide candidate data")
            else:
                with st.spinner("🔄 Analyzing requirements and matching candidates..."):
                    try:
                        # Initialize agent
                        agent = TalentMatchingAgent()
                        
                        # Process matching request
                        result = agent.process_matching_request(
                            user_data=user_data,
                            srs=srs,
                            include_reasoning=options["include_reasoning"],
                            top_k=options["top_k"]
                        )
                        
                        if result.get("success"):
                            # Filter by minimum score
                            filtered_matches = [
                                m for m in result.get("matches", [])
                                if m["match_score"] >= options["min_score"]
                            ]
                            result["matches"] = filtered_matches
                            result["matches_found"] = len(filtered_matches)
                            
                            st.session_state.result = result
                            st.session_state.matches = filtered_matches
                            
                            st.success(f"✅ Found {len(filtered_matches)} matching candidates!")
                            st.info("👉 Switch to the 'Results' tab to view details")
                        else:
                            st.error(f"❌ Matching failed: {result.get('error')}")
                    
                    except Exception as e:
                        st.error(f"❌ An error occurred: {str(e)}")
                        st.exception(e)
    
    with tab2:
        if st.session_state.result is None:
            st.info("👈 Run the matching process in the 'Input & Matching' tab first")
        else:
            result = st.session_state.result
            matches = st.session_state.matches
            
            # Display summary
            ResultsDisplay.render_summary(result)
            
            st.markdown("---")
            
            # Display SRS analysis
            ResultsDisplay.render_srs_analysis(result.get("srs_analysis"))
            
            st.markdown("---")
            
            if matches:
                # Display matches table
                ResultsDisplay.render_matches_table(matches)
                
                st.markdown("---")
                
                # Display visualizations
                ResultsDisplay.render_visualizations(matches)
                
                st.markdown("---")
                
                # Display detailed matches
                ResultsDisplay.render_detailed_matches(matches)
                
                st.markdown("---")
                
                # Export options
                ResultsDisplay.render_export_options(matches)
            else:
                st.warning("⚠️ No candidates met the minimum match score threshold")
                st.info("Try lowering the minimum score or adjusting your requirements")

if __name__ == "__main__":
    main()