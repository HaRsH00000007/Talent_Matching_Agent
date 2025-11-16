from typing import List, Dict, Any
from core.embeddings import GeminiEmbeddings
from config.settings import settings
import json

class TalentMatcher:
    """Core talent matching logic using embeddings"""
    
    def __init__(self):
        """Initialize matcher with embeddings service"""
        self.embeddings = GeminiEmbeddings()
    
    def prepare_candidate_text(self, candidate: Dict) -> str:
        """
        Convert candidate data to text for embedding
        
        Args:
            candidate: Candidate dictionary
            
        Returns:
            Text representation of candidate
        """
        skills = ", ".join(candidate.get("skills", []))
        position = candidate.get("position", "")
        experience = candidate.get("experience_years", 0)
        
        text = f"Position: {position}. Skills: {skills}. Experience: {experience} years."
        return text
    
    def calculate_skill_overlap(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        """
        Calculate direct skill overlap
        
        Args:
            candidate_skills: List of candidate's skills
            required_skills: List of required skills
            
        Returns:
            Overlap score between 0 and 1
        """
        if not required_skills:
            return 0.5
        
        candidate_skills_lower = [skill.lower() for skill in candidate_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        overlap = len(set(candidate_skills_lower) & set(required_skills_lower))
        return overlap / len(required_skills_lower) if required_skills_lower else 0
    
    def match_candidates(
        self, 
        candidates: List[Dict], 
        srs: str,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Match candidates to SRS requirements
        
        Args:
            candidates: List of candidate dictionaries
            srs: Software Requirements Specification text
            top_k: Number of top candidates to return
            
        Returns:
            List of matched candidates with scores
        """
        if top_k is None:
            top_k = settings.MAX_CANDIDATES
        
        # Generate SRS embedding
        srs_embedding = self.embeddings.embed_query(srs)
        if not srs_embedding:
            print("Failed to generate SRS embedding")
            return []
        
        # Calculate matches for each candidate
        matches = []
        for candidate in candidates:
            # Generate candidate embedding
            candidate_text = self.prepare_candidate_text(candidate)
            candidate_embedding = self.embeddings.embed_text(candidate_text)
            
            if not candidate_embedding:
                continue
            
            # Calculate semantic similarity
            semantic_score = self.embeddings.cosine_similarity(
                srs_embedding, 
                candidate_embedding
            )
            
            # Calculate additional factors
            rating_score = candidate.get("total_ratings", 0) / 5.0
            experience_score = min(candidate.get("experience_years", 0) / 10.0, 1.0)
            
            # Availability bonus
            availability_bonus = 1.2 if candidate.get("availability") == "available" else 0.8
            
            # Weighted final score
            final_score = (
                semantic_score * 0.6 +
                rating_score * 0.2 +
                experience_score * 0.2
            ) * availability_bonus
            
            matches.append({
                "candidate": candidate,
                "match_score": round(final_score, 3),
                "semantic_score": round(semantic_score, 3),
                "rating_score": round(rating_score, 3),
                "experience_score": round(experience_score, 3),
                "availability": candidate.get("availability", "unknown")
            })
        
        # Sort by match score and return top_k
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        return matches[:top_k]
    
    def filter_by_minimum_score(
        self, 
        matches: List[Dict[str, Any]], 
        min_score: float = None
    ) -> List[Dict[str, Any]]:
        """
        Filter matches by minimum score threshold
        
        Args:
            matches: List of matched candidates
            min_score: Minimum score threshold
            
        Returns:
            Filtered list of matches
        """
        if min_score is None:
            min_score = settings.MIN_MATCH_SCORE
        
        return [m for m in matches if m["match_score"] >= min_score]