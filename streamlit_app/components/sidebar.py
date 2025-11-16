import streamlit as st
from config.settings import settings

class Sidebar:
    """Render sidebar with app info and settings"""
    
    @staticmethod
    def render():
        """Render complete sidebar"""
        with st.sidebar:
            st.title("🎯 Talent Matcher")
            st.markdown("---")
            
            Sidebar._render_info()
            st.markdown("---")
            Sidebar._render_api_status()
            st.markdown("---")
            Sidebar._render_about()
    
    @staticmethod
    def _render_info():
        """Render app information"""
        st.subheader("ℹ️ About")
        st.markdown("""
        This AI-powered agent matches candidates to project requirements using:
        
        - **Gemini Embeddings**: Lightweight semantic matching
        - **GROQ LLM**: Requirement analysis and reasoning
        - **Smart Scoring**: Multi-factor candidate evaluation
        """)
    
    @staticmethod
    def _render_api_status():
        """Render API connection status"""
        st.subheader("🔌 API Status")
        
        # Check GROQ key
        if settings.GROQ_API_KEY:
            st.success("✅ GROQ Connected")
        else:
            st.error("❌ GROQ Key Missing")
        
        # Check Gemini key
        if settings.GEMINI_API_KEY:
            st.success("✅ Gemini Connected")
        else:
            st.error("❌ Gemini Key Missing")
    
    @staticmethod
    def _render_about():
        """Render about section"""
        st.subheader("📚 How It Works")
        
        with st.expander("Matching Process"):
            st.markdown("""
            1. **SRS Analysis**: GROQ analyzes requirements
            2. **Embedding Generation**: Gemini creates semantic embeddings
            3. **Candidate Matching**: Compare embeddings using cosine similarity
            4. **Score Calculation**: Weighted scoring with multiple factors
            5. **AI Reasoning**: GROQ explains top matches
            """)
        
        with st.expander("Scoring Factors"):
            st.markdown("""
            - **Semantic Match** (60%): Skills & requirements alignment
            - **Rating** (20%): Candidate performance history
            - **Experience** (20%): Years of relevant experience
            - **Availability Bonus**: 20% boost for available candidates
            """)
        
        st.markdown("---")
        st.caption("Built with Streamlit • Powered by Gemini & GROQ")
    
    @staticmethod
    def render_help():
        """Render help section"""
        st.sidebar.markdown("---")
        with st.sidebar.expander("❓ Need Help?"):
            st.markdown("""
            **Input Format:**
            - SRS: Markdown text with requirements
            - Candidates: JSON array with id, skills, position
            
            **Tips:**
            - Use sample data to test
            - Adjust minimum score for filtering
            - Enable reasoning for insights
            
            **Troubleshooting:**
            - Check API keys in .env
            - Validate JSON format
            - Ensure internet connection
            """)