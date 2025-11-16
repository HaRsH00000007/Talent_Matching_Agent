from groq import Groq
from typing import Dict, Any
from config.settings import settings

class GroqClient:
    """Client for GROQ API interactions"""
    
    def __init__(self):
        """Initialize GROQ client"""
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
    
    def extract_requirements(self, srs: str) -> Dict[str, Any]:
        """
        Extract key requirements from SRS using GROQ
        
        Args:
            srs: Software Requirements Specification text
            
        Returns:
            Dictionary containing extracted requirements
        """
        prompt = f"""
        Analyze the following Software Requirements Specification (SRS) and extract:
        1. Required technical skills (list them)
        2. Required positions/roles (list them)
        3. Experience level needed (junior/mid/senior)
        4. Project duration and timeline
        5. Key technical challenges
        
        SRS:
        {srs}
        
        Return the response in a structured format with clear sections.
        Focus on extracting specific technical skills and roles needed.
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert technical recruiter who analyzes project requirements."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.3,
                max_tokens=1024
            )
            
            return {
                "success": True,
                "analysis": response.choices[0].message.content,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "analysis": ""
            }
    
    def generate_match_reasoning(self, candidate: Dict, srs_summary: str, match_score: float) -> str:
        """
        Generate human-readable reasoning for why a candidate matches
        
        Args:
            candidate: Candidate information
            srs_summary: Summary of SRS requirements
            match_score: Calculated match score
            
        Returns:
            Reasoning text
        """
        prompt = f"""
        Explain why this candidate is a good match for the project (match score: {match_score:.2f}):
        
        Candidate:
        - Position: {candidate.get('position', 'N/A')}
        - Skills: {', '.join(candidate.get('skills', []))}
        - Experience: {candidate.get('experience_years', 0)} years
        
        Project Requirements:
        {srs_summary}
        
        Provide a brief 2-3 sentence explanation of the match.
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.5,
                max_tokens=256
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Match score: {match_score:.2f} - Error generating reasoning: {str(e)}"