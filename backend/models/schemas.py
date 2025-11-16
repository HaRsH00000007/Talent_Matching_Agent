from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum

class AvailabilityStatus(str, Enum):
    """Candidate availability status"""
    AVAILABLE = "available"
    BUSY = "busy"
    UNAVAILABLE = "unavailable"

class CandidateBase(BaseModel):
    """Base candidate schema"""
    name: str = Field(..., description="Candidate name")
    position: str = Field(..., description="Job position/role")
    skills: List[str] = Field(..., description="List of skills")
    experience_years: int = Field(ge=0, description="Years of experience")
    total_ratings: float = Field(ge=0, le=5, description="Performance rating out of 5")
    projects_completed: int = Field(ge=0, description="Number of completed projects")
    availability: AvailabilityStatus = Field(default=AvailabilityStatus.AVAILABLE)
    
    @validator('skills')
    def validate_skills(cls, v):
        if not v:
            raise ValueError("Skills list cannot be empty")
        return v

class CandidateCreate(CandidateBase):
    """Schema for creating a new candidate"""
    pass

class CandidateUpdate(BaseModel):
    """Schema for updating a candidate"""
    name: Optional[str] = None
    position: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: Optional[int] = Field(None, ge=0)
    total_ratings: Optional[float] = Field(None, ge=0, le=5)
    projects_completed: Optional[int] = Field(None, ge=0)
    availability: Optional[AvailabilityStatus] = None

class Candidate(CandidateBase):
    """Complete candidate schema with ID"""
    id: str = Field(..., description="Unique candidate identifier")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "usr_001",
                "name": "John Doe",
                "position": "Backend Developer",
                "skills": ["Python", "FastAPI", "PostgreSQL"],
                "experience_years": 5,
                "total_ratings": 4.8,
                "projects_completed": 23,
                "availability": "available"
            }
        }

class MatchRequest(BaseModel):
    """Request schema for matching candidates"""
    srs: str = Field(..., description="Software Requirements Specification")
    user_data: Optional[List[Dict[str, Any]]] = Field(
        None, 
        description="List of candidates (optional, uses database if not provided)"
    )
    top_k: int = Field(default=10, ge=1, le=50, description="Number of top matches")
    min_score: float = Field(default=0.5, ge=0, le=1, description="Minimum match score")
    include_reasoning: bool = Field(default=True, description="Generate AI reasoning")
    
    class Config:
        json_schema_extra = {
            "example": {
                "srs": "Build a web application using React and FastAPI...",
                "top_k": 10,
                "min_score": 0.5,
                "include_reasoning": True
            }
        }

class AnalyzeSRSRequest(BaseModel):
    """Request schema for SRS analysis only"""
    srs: str = Field(..., description="Software Requirements Specification")
    
    class Config:
        json_schema_extra = {
            "example": {
                "srs": "Build a microservices architecture with Python and Docker..."
            }
        }

class BatchMatchRequest(BaseModel):
    """Request schema for batch matching multiple SRS"""
    srs_list: List[str] = Field(..., description="List of SRS documents")
    user_data: Optional[List[Dict[str, Any]]] = None
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.5, ge=0, le=1)
    include_reasoning: bool = Field(default=False)

class MatchScore(BaseModel):
    """Individual score breakdown"""
    semantic_score: float = Field(..., description="Semantic similarity score")
    rating_score: float = Field(..., description="Rating-based score")
    experience_score: float = Field(..., description="Experience-based score")
    match_score: float = Field(..., description="Final weighted score")
    availability: str = Field(..., description="Candidate availability")

class MatchResult(BaseModel):
    """Single match result"""
    candidate: Candidate
    scores: MatchScore
    reasoning: Optional[str] = Field(None, description="AI-generated reasoning")

class MatchResponse(BaseModel):
    """Response schema for matching"""
    success: bool
    message: Optional[str] = None
    srs_analysis: Optional[str] = None
    total_candidates: int
    matches_found: int
    matches: List[MatchResult]
    token_usage: Optional[Dict[str, int]] = None
    processing_time_ms: Optional[float] = None

class AnalyzeSRSResponse(BaseModel):
    """Response schema for SRS analysis"""
    success: bool
    analysis: str
    token_usage: Dict[str, int]

class BatchMatchResponse(BaseModel):
    """Response schema for batch matching"""
    success: bool
    results: List[MatchResponse]
    total_processing_time_ms: float

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    services: Dict[str, bool]
    timestamp: str

class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
    status_code: int