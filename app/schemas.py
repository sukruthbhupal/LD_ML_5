from pydantic import BaseModel
from typing import List, Optional

class UserCreate(BaseModel):
    name: str
    email: str
    skills: str
    experience: int

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    skills: str
    experience: int
    
    class Config:
        from_attributes = True

class JobResponse(BaseModel):
    id: int
    job_title: str
    skills_required: str
    description: str
    experience_required: int
    
    class Config:
        from_attributes = True

class RecommendationResponseItem(BaseModel):
    job_id: int
    job_title: str
    skills_required: str
    match_percentage: float
    missing_skills: List[str]
    description: str
    experience_required: int

class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: List[RecommendationResponseItem]

class RecommendRequest(BaseModel):
    user_id: int
