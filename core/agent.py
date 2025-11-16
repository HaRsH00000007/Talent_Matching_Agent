from typing import List, Dict, Any
from core.matcher import TalentMatcher
from core.groq_client import GroqClient
from config.settings import settings

class TalentMatchingAgent:
    """Main orchestrator for talent matching workflow"""
    
    def __init__(self):
        """Initialize agent with required services"""
        self.matcher = TalentMatcher()
        self.groq_client = GroqClient()
    
    def process_matching_request(
        self, 
        user_data: List[Dict], 
        srs: str,
        include_reasoning: bool = True,
        top_k: int = None
    ) -> Dict[str, Any]:
        """
        Process complete talent matching request
        
        Args:
            user_data: List of candidate dictionaries
            srs: Software Requirements Specification
            include_reasoning: Whether to generate AI reasoning
            top_k: Number of top candidates to return
            
        Returns:
            Dictionary containing matches and analysis
        """
        try:
            # Step 1: Analyze SRS requirements
            print("🔍 Analyzing SRS requirements...")
            srs_analysis = self.groq_client.extract_requirements(srs)
            
            if not srs_analysis.get("success"):
                return {
                    "success": False,
                    "error": "Failed to analyze SRS",
                    "details": srs_analysis.get("error")
                }
            
            # Step 2: Match candidates
            print(f"🎯 Matching {len(user_data)} candidates...")
            matches = self.matcher.match_candidates(
                candidates=user_data,
                srs=srs,
                top_k=top_k or settings.MAX_CANDIDATES
            )
            
            # Step 3: Filter by minimum score
            filtered_matches = self.matcher.filter_by_minimum_score(matches)
            
            # Step 4: Generate reasoning for top matches (optional)
            if include_reasoning and filtered_matches:
                print("💡 Generating match reasoning...")
                for match in filtered_matches[:5]:  # Only top 5 for performance
                    reasoning = self.groq_client.generate_match_reasoning(
                        candidate=match["candidate"],
                        srs_summary=srs_analysis.get("analysis", "")[:500],
                        match_score=match["match_score"]
                    )
                    match["reasoning"] = reasoning
            
            return {
                "success": True,
                "srs_analysis": srs_analysis.get("analysis"),
                "total_candidates": len(user_data),
                "matches_found": len(filtered_matches),
                "matches": filtered_matches,
                "token_usage": srs_analysis.get("usage", {})
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "matches": []
            }
    
    def quick_match(
        self, 
        user_data: List[Dict], 
        srs: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Quick matching without detailed reasoning
        
        Args:
            user_data: List of candidates
            srs: Requirements specification
            top_k: Number of results
            
        Returns:
            List of matched candidates
        """
        matches = self.matcher.match_candidates(
            candidates=user_data,
            srs=srs,
            top_k=top_k
        )
        return matches
    
    def get_candidate_summary(self, match: Dict[str, Any]) -> str:
        """
        Generate a summary string for a matched candidate
        
        Args:
            match: Match dictionary
            
        Returns:
            Formatted summary string
        """
        candidate = match["candidate"]
        name = candidate.get("name", "Unknown")
        position = candidate.get("position", "N/A")
        experience = candidate.get("experience_years", 0)
        skills = ", ".join(candidate.get("skills", [])[:5])
        match_score = match["match_score"]
        
        summary = f"""
**{name}** - {position}
- Match Score: {match_score:.1%}
- Experience: {experience} years
- Key Skills: {skills}
- Availability: {match.get("availability", "unknown")}
        """
        return summary.strip()