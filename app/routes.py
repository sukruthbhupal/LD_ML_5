from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from . import schemas, models, recommender, database
from typing import List

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/results", response_class=HTMLResponse)
def results_page(request: Request, user_id: int):
    return templates.TemplateResponse("results.html", {"request": request, "user_id": user_id})

@router.post("/users", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        # Update user skills and experience if exists
        db_user.skills = user.skills
        db_user.experience = user.experience
        db_user.name = user.name
        db.commit()
        db.refresh(db_user)
        return db_user
    
    db_user = models.User(
        name=user.name,
        email=user.email,
        skills=user.skills,
        experience=user.experience
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/jobs", response_model=List[schemas.JobResponse])
def get_jobs(db: Session = Depends(database.get_db), skip: int = 0, limit: int = 100):
    jobs = db.query(models.Job).offset(skip).limit(limit).all()
    return jobs

@router.post("/recommend", response_model=schemas.RecommendationResponse)
def get_job_recommendation(request: schemas.RecommendRequest, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    recommended_jobs = recommender.get_recommendations(user, db)
    
    # Store recommendations in DB
    db.query(models.Recommendation).filter(models.Recommendation.user_id == user.id).delete()
    for rec in recommended_jobs:
        db_rec = models.Recommendation(
            user_id=user.id,
            job_id=rec["job_id"],
            score=rec["match_percentage"]
        )
        db.add(db_rec)
    db.commit()
    
    return schemas.RecommendationResponse(
        user_id=user.id,
        recommendations=recommended_jobs
    )

@router.get("/recommend/{user_id}", response_model=schemas.RecommendationResponse)
def get_stored_recommendations(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    recs = db.query(models.Recommendation).filter(models.Recommendation.user_id == user_id).order_by(models.Recommendation.score.desc()).all()
    
    result_items = []
    for r in recs:
        job = db.query(models.Job).filter(models.Job.id == r.job_id).first()
        if job:
            from .utils import extract_missing_skills
            missing_skills = extract_missing_skills(user.skills, job.skills_required)
            result_items.append({
                "job_id": job.id,
                "job_title": job.job_title,
                "skills_required": job.skills_required,
                "match_percentage": r.score,
                "missing_skills": missing_skills,
                "description": job.description,
                "experience_required": job.experience_required
            })
            
    return schemas.RecommendationResponse(
        user_id=user_id,
        recommendations=result_items
    )
