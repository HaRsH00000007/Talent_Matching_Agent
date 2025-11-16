from typing import List, Dict, Any, Optional
import time
from core.agent import TalentMatchingAgent
from backend.models.schemas import (
    MatchRequest, MatchResponse, MatchResult, MatchScore, Candidate
)
from backend.models.database import db

class MatchingService:
    """Service layer for talent matching operations"""
    
    def __init__(self):
        """Initialize matching service"""
        self.agent = TalentMatchingAgent()
    
    def perform_matching(self, request: MatchRequest) -> MatchResponse:
        """
        Perform talent matching based on request
        
        Args:
            request: MatchRequest object
            
        Returns:
            MatchResponse with results
        """
        start_time = time.time()
        
        try:
            # Use provided user_data or fetch from database
            user_data = request.user_data
            if not user_data:
                user_data = db.get_all_candidates()
            
            if not user_data:
                return MatchResponse(
                    success=False,
                    message="No candidates available",
                    total_candidates=0,
                    matches_found=0,
                    matches=[]
                )
            
            # Perform matching using agent
            result = self.agent.process_matching_request(
                user_data=user_data,
                srs=request.srs,
                include_reasoning=request.include_reasoning,
                top_k=request.top_k
            )
            
            if not result.get("success"):
                return MatchResponse(
                    success=False,
                    message=result.get("error", "Matching failed"),
                    total_candidates=len(user_data),
                    matches_found=0,
                    matches=[]
                )
            
            # Filter by minimum score
            matches = result.get("matches", [])
            filtered_matches = [
                m for m in matches 
                if m["match_score"] >= request.min_score
            ]
            
            # Convert to response format
            match_results = self._convert_to_match_results(filtered_matches)
            
            processing_time = (time.time() - start_time) * 1000
            
            return MatchResponse(
                success=True,
                message=f"Found {len(match_results)} matching candidates",
                srs_analysis=result.get("srs_analysis"),
                total_candidates=len(user_data),
                matches_found=len(match_results),
                matches=match_results,
                token_usage=result.get("token_usage"),
                processing_time_ms=round(processing_time, 2)
            )
            
        except Exception as e:
            return MatchResponse(
                success=False,
                message=f"Error during matching: {str(e)}",
                total_candidates=0,
                matches_found=0,
                matches=[]
            )
    
    def analyze_srs_only(self, srs: str) -> Dict[str, Any]:
        """
        Analyze SRS without matching
        
        Args:
            srs: Software Requirements Specification
            
        Returns:
            Dictionary with analysis results
        """
        try:
            result = self.agent.groq_client.extract_requirements(srs)
            return result
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "analysis": ""
            }
    
    def batch_matching(
        self, 
        srs_list: List[str],
        user_data: Optional[List[Dict]] = None,
        top_k: int = 5,
        min_score: float = 0.5,
        include_reasoning: bool = False
    ) -> List[MatchResponse]:
        """
        Perform batch matching for multiple SRS documents
        
        Args:
            srs_list: List of SRS documents
            user_data: Optional candidate data
            top_k: Number of top matches per SRS
            min_score: Minimum match score
            include_reasoning: Include AI reasoning
            
        Returns:
            List of MatchResponse objects
        """
        results = []
        
        for srs in srs_list:
            request = MatchRequest(
                srs=srs,
                user_data=user_data,
                top_k=top_k,
                min_score=min_score,
                include_reasoning=include_reasoning
            )
            result = self.perform_matching(request)
            results.append(result)
        
        return results
    
    def _convert_to_match_results(
        self, 
        matches: List[Dict[str, Any]]
    ) -> List[MatchResult]:
        """
        Convert internal match format to API response format
        
        Args:
            matches: List of match dictionaries
            
        Returns:
            List of MatchResult objects
        """
        results = []
        
        for match in matches:
            candidate_data = match["candidate"]
            
            # Create Candidate object
            candidate = Candidate(**candidate_data)
            
            # Create MatchScore object
            scores = MatchScore(
                semantic_score=match.get("semantic_score", 0),
                rating_score=match.get("rating_score", 0),
                experience_score=match.get("experience_score", 0),
                match_score=match.get("match_score", 0),
                availability=match.get("availability", "unknown")
            )
            
            # Create MatchResult
            result = MatchResult(
                candidate=candidate,
                scores=scores,
                reasoning=match.get("reasoning")
            )
            
            results.append(result)
        
        return results

# Global service instance
matching_service = MatchingService()