import streamlit as st
from typing import List, Dict, Any
from streamlit_app.utils.data_handler import DataHandler
from streamlit_app.utils.visualization import Visualizer

class ResultsDisplay:
    """Display matching results in various formats"""
    
    @staticmethod
    def render_summary(result: Dict[str, Any]):
        """
        Render summary statistics
        
        Args:
            result: Result dictionary from agent
        """
        st.subheader("📊 Matching Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Candidates",
                result.get("total_candidates", 0)
            )
        
        with col2:
            st.metric(
                "Matches Found",
                result.get("matches_found", 0)
            )
        
        with col3:
            if result.get("matches"):
                avg_score = sum(m["match_score"] for m in result["matches"]) / len(result["matches"])
                st.metric(
                    "Avg Match Score",
                    f"{avg_score:.1%}"
                )
        
        with col4:
            tokens = result.get("token_usage", {})
            st.metric(
                "Tokens Used",
                tokens.get("total_tokens", 0)
            )
    
    @staticmethod
    def render_srs_analysis(analysis: str):
        """
        Render SRS analysis from GROQ
        
        Args:
            analysis: Analysis text
        """
        if not analysis:
            return
        
        with st.expander("🔍 SRS Analysis", expanded=False):
            st.markdown(analysis)
    
    @staticmethod
    def render_matches_table(matches: List[Dict[str, Any]]):
        """
        Render matches as a table
        
        Args:
            matches: List of match dictionaries
        """
        if not matches:
            st.warning("No matches found")
            return
        
        st.subheader("🎯 Matched Candidates")
        
        df = DataHandler.matches_to_dataframe(matches)
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    @staticmethod
    def render_detailed_matches(matches: List[Dict[str, Any]]):
        """
        Render detailed match cards
        
        Args:
            matches: List of matches
        """
        if not matches:
            return
        
        st.subheader("📋 Detailed Match Information")
        
        for i, match in enumerate(matches, 1):
            candidate = match["candidate"]
            
            with st.expander(
                f"#{i} - {candidate.get('name', 'Unknown')} "
                f"({match['match_score']:.1%} match)",
                expanded=(i <= 3)
            ):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Position:** {candidate.get('position', 'N/A')}")
                    st.markdown(f"**Experience:** {candidate.get('experience_years', 0)} years")
                    st.markdown(f"**Rating:** {candidate.get('total_ratings', 0):.1f}/5.0")
                    st.markdown(f"**Availability:** {match.get('availability', 'unknown')}")
                    
                    st.markdown("**Skills:**")
                    skills = candidate.get('skills', [])
                    skill_cols = st.columns(min(3, len(skills)))
                    for idx, skill in enumerate(skills):
                        with skill_cols[idx % len(skill_cols)]:
                            st.badge(skill, icon="✔️")

                
                with col2:
                    st.markdown("**Score Breakdown:**")
                    st.progress(match.get("semantic_score", 0), text=f"Semantic: {match.get('semantic_score', 0):.1%}")
                    st.progress(match.get("rating_score", 0), text=f"Rating: {match.get('rating_score', 0):.1%}")
                    st.progress(match.get("experience_score", 0), text=f"Experience: {match.get('experience_score', 0):.1%}")
                
                # Show reasoning if available
                if match.get("reasoning"):
                    st.markdown("**AI Reasoning:**")
                    st.info(match["reasoning"])
    
    @staticmethod
    def render_visualizations(matches: List[Dict[str, Any]]):
        """
        Render various charts and visualizations
        
        Args:
            matches: List of matches
        """
        if not matches:
            return
        
        st.subheader("📈 Visualizations")
        
        tab1, tab2, tab3 = st.tabs(["Match Scores", "Availability", "Experience"])
        
        with tab1:
            fig = Visualizer.create_match_score_chart(matches)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            fig = Visualizer.create_availability_pie(matches)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            fig = Visualizer.create_experience_distribution(matches)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def render_export_options(matches: List[Dict[str, Any]]):
        """
        Render data export options
        
        Args:
            matches: List of matches
        """
        if not matches:
            return
        
        st.subheader("💾 Export Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            json_export = DataHandler.export_matches_json(matches)
            st.download_button(
                label="Download as JSON",
                data=json_export,
                file_name="matched_candidates.json",
                mime="application/json"
            )
        
        with col2:
            df = DataHandler.matches_to_dataframe(matches)
            csv_export = df.to_csv(index=False)
            st.download_button(
                label="Download as CSV",
                data=csv_export,
                file_name="matched_candidates.csv",
                mime="text/csv"
            )