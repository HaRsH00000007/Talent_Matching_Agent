import json
from typing import List, Dict, Any
import pandas as pd

class DataHandler:
    """Handle data loading and parsing for Streamlit app"""
    
    @staticmethod
    def load_dummy_users(file_path: str = "data/dummy_users.json") -> List[Dict]:
        """
        Load dummy user data from JSON file
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of user dictionaries
        """
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading dummy users: {e}")
            return []
    
    @staticmethod
    def load_sample_srs(file_path: str = "data/sample_srs.md") -> str:
        """
        Load sample SRS from markdown file
        
        Args:
            file_path: Path to markdown file
            
        Returns:
            SRS content as string
        """
        try:
            with open(file_path, 'r') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading sample SRS: {e}")
            return ""
    
    @staticmethod
    def parse_json_input(json_string: str) -> Dict[str, Any]:
        """
        Parse JSON input from user
        
        Args:
            json_string: JSON as string
            
        Returns:
            Parsed dictionary or None on error
        """
        try:
            return json.loads(json_string)
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON: {str(e)}"}
    
    @staticmethod
    def validate_user_data(data: List[Dict]) -> tuple[bool, str]:
        """
        Validate user data structure
        
        Args:
            data: List of user dictionaries
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(data, list):
            return False, "User data must be a list"
        
        if not data:
            return False, "User data cannot be empty"
        
        required_fields = ["id", "skills", "position"]
        
        for i, user in enumerate(data):
            if not isinstance(user, dict):
                return False, f"User at index {i} must be a dictionary"
            
            for field in required_fields:
                if field not in user:
                    return False, f"User at index {i} missing required field: {field}"
            
            if not isinstance(user["skills"], list):
                return False, f"User at index {i}: skills must be a list"
        
        return True, ""
    
    @staticmethod
    def matches_to_dataframe(matches: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Convert matches to pandas DataFrame for display
        
        Args:
            matches: List of match dictionaries
            
        Returns:
            DataFrame with match information
        """
        if not matches:
            return pd.DataFrame()
        
        rows = []
        for match in matches:
            candidate = match["candidate"]
            rows.append({
                "Name": candidate.get("name", "N/A"),
                "Position": candidate.get("position", "N/A"),
                "Match Score": f"{match['match_score']:.1%}",
                "Experience": f"{candidate.get('experience_years', 0)} years",
                "Rating": f"{candidate.get('total_ratings', 0):.1f}/5.0",
                "Skills": ", ".join(candidate.get("skills", [])[:3]),
                "Availability": match.get("availability", "unknown")
            })
        
        return pd.DataFrame(rows)
    
    @staticmethod
    def export_matches_json(matches: List[Dict[str, Any]]) -> str:
        """
        Export matches as JSON string
        
        Args:
            matches: List of matches
            
        Returns:
            JSON string
        """
        export_data = []
        for match in matches:
            export_data.append({
                "candidate_id": match["candidate"].get("id"),
                "name": match["candidate"].get("name"),
                "position": match["candidate"].get("position"),
                "match_score": match["match_score"],
                "skills": match["candidate"].get("skills", []),
                "reasoning": match.get("reasoning", "")
            })
        
        return json.dumps(export_data, indent=2)