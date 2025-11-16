import json
from typing import List, Optional, Dict, Any
from pathlib import Path
import uuid
from backend.models.schemas import Candidate, CandidateCreate, CandidateUpdate

class InMemoryDatabase:
    """
    In-memory database for candidates
    This can be replaced with PostgreSQL/MongoDB later
    """
    
    def __init__(self, data_file: str = "data/dummy_users.json"):
        """Initialize database with optional data file"""
        self.data_file = Path(data_file)
        self.candidates: Dict[str, Dict] = {}
        self._load_data()
    
    def _load_data(self):
        """Load initial data from JSON file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for candidate in data:
                        self.candidates[candidate['id']] = candidate
            except Exception as e:
                print(f"Error loading data: {e}")
    
    def _save_data(self):
        """Save data to JSON file (optional persistence)"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(list(self.candidates.values()), f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def get_all_candidates(self) -> List[Dict[str, Any]]:
        """Get all candidates"""
        return list(self.candidates.values())
    
    def get_candidate(self, candidate_id: str) -> Optional[Dict[str, Any]]:
        """Get candidate by ID"""
        return self.candidates.get(candidate_id)
    
    def create_candidate(self, candidate_data: CandidateCreate) -> Candidate:
        """Create new candidate"""
        candidate_id = f"usr_{uuid.uuid4().hex[:8]}"
        candidate_dict = candidate_data.model_dump()
        candidate_dict['id'] = candidate_id
        
        self.candidates[candidate_id] = candidate_dict
        self._save_data()
        
        return Candidate(**candidate_dict)
    
    def update_candidate(
        self, 
        candidate_id: str, 
        update_data: CandidateUpdate
    ) -> Optional[Candidate]:
        """Update existing candidate"""
        if candidate_id not in self.candidates:
            return None
        
        # Update only provided fields
        update_dict = update_data.model_dump(exclude_unset=True)
        self.candidates[candidate_id].update(update_dict)
        self._save_data()
        
        return Candidate(**self.candidates[candidate_id])
    
    def delete_candidate(self, candidate_id: str) -> bool:
        """Delete candidate by ID"""
        if candidate_id in self.candidates:
            del self.candidates[candidate_id]
            self._save_data()
            return True
        return False
    
    def search_candidates(
        self, 
        skills: Optional[List[str]] = None,
        position: Optional[str] = None,
        min_experience: Optional[int] = None,
        availability: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search candidates with filters"""
        results = []
        
        for candidate in self.candidates.values():
            # Apply filters
            if skills:
                candidate_skills = [s.lower() for s in candidate.get('skills', [])]
                if not any(skill.lower() in candidate_skills for skill in skills):
                    continue
            
            if position:
                if position.lower() not in candidate.get('position', '').lower():
                    continue
            
            if min_experience is not None:
                if candidate.get('experience_years', 0) < min_experience:
                    continue
            
            if availability:
                if candidate.get('availability') != availability:
                    continue
            
            results.append(candidate)
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        total = len(self.candidates)
        
        if total == 0:
            return {
                "total_candidates": 0,
                "avg_experience": 0,
                "avg_rating": 0,
                "available_count": 0
            }
        
        total_exp = sum(c.get('experience_years', 0) for c in self.candidates.values())
        total_rating = sum(c.get('total_ratings', 0) for c in self.candidates.values())
        available = sum(1 for c in self.candidates.values() if c.get('availability') == 'available')
        
        return {
            "total_candidates": total,
            "avg_experience": round(total_exp / total, 1),
            "avg_rating": round(total_rating / total, 2),
            "available_count": available,
            "availability_rate": round(available / total * 100, 1)
        }

# Global database instance
db = InMemoryDatabase()