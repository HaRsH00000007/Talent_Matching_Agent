from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
import time
from datetime import datetime

from backend.models.schemas import (
    Candidate, CandidateCreate, CandidateUpdate,
    MatchRequest, MatchResponse, AnalyzeSRSRequest, AnalyzeSRSResponse,
    BatchMatchRequest, BatchMatchResponse, HealthResponse, ErrorResponse
)
from backend.services.matching_service import matching_service
from backend.models.database import db
from config.settings import settings

# Create router
router = APIRouter()

# Health Check
@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"]
)
async def health_check():
    """Check API health and service status"""
    try:
        # Check if API keys are configured
        groq_status = bool(settings.GROQ_API_KEY)
        gemini_status = bool(settings.GEMINI_API_KEY)
        
        return HealthResponse(
            status="healthy" if (groq_status and gemini_status) else "degraded",
            version="1.0.0",
            services={
                "groq": groq_status,
                "gemini": gemini_status,
                "database": True
            },
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Health check failed: {str(e)}"
        )

# Matching Endpoints
@router.post(
    "/match",
    response_model=MatchResponse,
    tags=["Matching"],
    summary="Match candidates to project requirements"
)
async def match_candidates(request: MatchRequest):
    """
    Main endpoint for matching candidates to SRS requirements.
    
    - Analyzes SRS document
    - Matches candidates using semantic similarity
    - Returns ranked list of best matches
    """
    try:
        result = matching_service.perform_matching(request)
        
        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.message
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Matching failed: {str(e)}"
        )

@router.post(
    "/analyze-srs",
    response_model=AnalyzeSRSResponse,
    tags=["Matching"],
    summary="Analyze SRS document only"
)
async def analyze_srs(request: AnalyzeSRSRequest):
    """
    Analyze SRS document without performing matching.
    
    Returns extracted requirements and analysis.
    """
    try:
        result = matching_service.analyze_srs_only(request.srs)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "SRS analysis failed")
            )
        
        return AnalyzeSRSResponse(
            success=True,
            analysis=result.get("analysis", ""),
            token_usage=result.get("usage", {})
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SRS analysis failed: {str(e)}"
        )

@router.post(
    "/batch-match",
    response_model=BatchMatchResponse,
    tags=["Matching"],
    summary="Batch match multiple SRS documents"
)
async def batch_match(request: BatchMatchRequest):
    """
    Perform matching for multiple SRS documents at once.
    
    Useful for comparing multiple projects or requirements.
    """
    try:
        start_time = time.time()
        
        results = matching_service.batch_matching(
            srs_list=request.srs_list,
            user_data=request.user_data,
            top_k=request.top_k,
            min_score=request.min_score,
            include_reasoning=request.include_reasoning
        )
        
        processing_time = (time.time() - start_time) * 1000
        
        return BatchMatchResponse(
            success=True,
            results=results,
            total_processing_time_ms=round(processing_time, 2)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch matching failed: {str(e)}"
        )

# Candidate CRUD Endpoints
@router.get(
    "/candidates",
    response_model=List[Candidate],
    tags=["Candidates"],
    summary="Get all candidates"
)
async def get_candidates(
    skills: Optional[str] = Query(None, description="Filter by skills (comma-separated)"),
    position: Optional[str] = Query(None, description="Filter by position"),
    min_experience: Optional[int] = Query(None, ge=0, description="Minimum experience years"),
    availability: Optional[str] = Query(None, description="Filter by availability status")
):
    """
    Get all candidates with optional filtering.
    
    Supports filtering by:
    - Skills
    - Position
    - Minimum experience
    - Availability status
    """
    try:
        # Parse skills if provided
        skills_list = skills.split(',') if skills else None
        
        if any([skills_list, position, min_experience, availability]):
            candidates = db.search_candidates(
                skills=skills_list,
                position=position,
                min_experience=min_experience,
                availability=availability
            )
        else:
            candidates = db.get_all_candidates()
        
        return [Candidate(**c) for c in candidates]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve candidates: {str(e)}"
        )

@router.get(
    "/candidates/{candidate_id}",
    response_model=Candidate,
    tags=["Candidates"],
    summary="Get candidate by ID"
)
async def get_candidate(candidate_id: str):
    """Get a specific candidate by their ID"""
    candidate = db.get_candidate(candidate_id)
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate with ID {candidate_id} not found"
        )
    
    return Candidate(**candidate)

@router.post(
    "/candidates",
    response_model=Candidate,
    status_code=status.HTTP_201_CREATED,
    tags=["Candidates"],
    summary="Create new candidate"
)
async def create_candidate(candidate: CandidateCreate):
    """Create a new candidate in the database"""
    try:
        new_candidate = db.create_candidate(candidate)
        return new_candidate
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create candidate: {str(e)}"
        )

@router.put(
    "/candidates/{candidate_id}",
    response_model=Candidate,
    tags=["Candidates"],
    summary="Update candidate"
)
async def update_candidate(candidate_id: str, update_data: CandidateUpdate):
    """Update an existing candidate's information"""
    updated_candidate = db.update_candidate(candidate_id, update_data)
    
    if not updated_candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate with ID {candidate_id} not found"
        )
    
    return updated_candidate

@router.delete(
    "/candidates/{candidate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Candidates"],
    summary="Delete candidate"
)
async def delete_candidate(candidate_id: str):
    """Delete a candidate from the database"""
    success = db.delete_candidate(candidate_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate with ID {candidate_id} not found"
        )
    
    return None

@router.get(
    "/candidates/stats/overview",
    tags=["Candidates"],
    summary="Get candidate statistics"
)
async def get_candidate_stats():
    """Get overview statistics about all candidates"""
    try:
        stats = db.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve statistics: {str(e)}"
        )