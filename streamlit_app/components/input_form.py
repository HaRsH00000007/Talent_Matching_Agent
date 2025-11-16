import streamlit as st
from streamlit_app.utils.data_handler import DataHandler

class InputForm:
    """Handle input forms for SRS and user data"""
    
    @staticmethod
    def render_srs_input() -> str:
        """
        Render SRS input section
        
        Returns:
            SRS text
        """
        st.subheader("📄 Software Requirements Specification (SRS)")
        
        # Option to use sample or custom SRS
        use_sample = st.checkbox("Use sample SRS", value=True)
        
        if use_sample:
            sample_srs = DataHandler.load_sample_srs()
            srs = st.text_area(
                "SRS Content",
                value=sample_srs,
                height=300,
                help="Edit or use the sample SRS provided"
            )
        else:
            srs = st.text_area(
                "Enter your SRS (Markdown format)",
                height=300,
                placeholder="Paste your Software Requirements Specification here..."
            )
        
        return srs
    
    @staticmethod
    def render_user_data_input() -> list:
        """
        Render user data input section
        
        Returns:
            List of user dictionaries
        """
        st.subheader("👥 Candidate Data")
        
        # Option to use dummy data or upload
        data_source = st.radio(
            "Data Source",
            options=["Use Dummy Data", "Upload JSON", "Paste JSON"],
            horizontal=True
        )
        
        user_data = []
        
        if data_source == "Use Dummy Data":
            user_data = DataHandler.load_dummy_users()
            st.success(f"✅ Loaded {len(user_data)} dummy candidates")
            
            # Show preview
            with st.expander("Preview Candidate Data"):
                st.json(user_data[:2])  # Show first 2 candidates
        
        elif data_source == "Upload JSON":
            uploaded_file = st.file_uploader(
                "Upload JSON file with candidate data",
                type=['json']
            )
            
            if uploaded_file:
                try:
                    import json
                    user_data = json.load(uploaded_file)
                    
                    is_valid, error_msg = DataHandler.validate_user_data(user_data)
                    if is_valid:
                        st.success(f"✅ Loaded {len(user_data)} candidates")
                    else:
                        st.error(f"❌ Invalid data: {error_msg}")
                        user_data = []
                except Exception as e:
                    st.error(f"❌ Error reading file: {e}")
        
        else:  # Paste JSON
            json_input = st.text_area(
                "Paste JSON data",
                height=200,
                placeholder='[{"id": "...", "skills": [...], "position": "..."}]'
            )
            
            if json_input:
                parsed = DataHandler.parse_json_input(json_input)
                if "error" in parsed:
                    st.error(f"❌ {parsed['error']}")
                else:
                    user_data = parsed if isinstance(parsed, list) else [parsed]
                    is_valid, error_msg = DataHandler.validate_user_data(user_data)
                    
                    if is_valid:
                        st.success(f"✅ Parsed {len(user_data)} candidates")
                    else:
                        st.error(f"❌ {error_msg}")
                        user_data = []
        
        return user_data
    
    @staticmethod
    def render_matching_options() -> dict:
        """
        Render matching configuration options
        
        Returns:
            Dictionary of options
        """
        st.subheader("⚙️ Matching Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            top_k = st.slider(
                "Number of top candidates",
                min_value=1,
                max_value=20,
                value=10,
                help="How many top matches to return"
            )
        
        with col2:
            include_reasoning = st.checkbox(
                "Generate AI reasoning",
                value=True,
                help="Use GROQ to explain why candidates match"
            )
        
        min_score = st.slider(
            "Minimum match score",
            min_value=0.0,
            max_value=1.0,
            value=0.5,
            step=0.05,
            help="Filter out candidates below this score"
        )
        
        return {
            "top_k": top_k,
            "include_reasoning": include_reasoning,
            "min_score": min_score
        }