from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from . import models, utils
import pandas as pd

def get_recommendations(user: models.User, db: Session, top_n: int = 5):
    jobs = db.query(models.Job).all()
    if not jobs:
        return []
    
    # Filter by experience (Advanced Feature 2)
    # Allows jobs requiring up to user's experience + 1 year
    eligible_jobs = [job for job in jobs if job.experience_required <= user.experience + 1]
    
    if not eligible_jobs:
        eligible_jobs = jobs # fallback if no jobs match experience criteria
        
    job_docs = [utils.clean_skills(job.skills_required) for job in eligible_jobs]
    user_doc = utils.clean_skills(user.skills)
    
    # Combine to build vocabulary
    all_docs = [user_doc] + job_docs
    
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_docs)
    
    # User vector is the first one, job vectors are the rest
    user_vector = tfidf_matrix[0]
    job_vectors = tfidf_matrix[1:]
    
    cosine_sim = cosine_similarity(user_vector, job_vectors).flatten()
    
    # Pair with jobs and scores
    results = []
    for i, score in enumerate(cosine_sim):
        job = eligible_jobs[i]
        missing_skills = utils.extract_missing_skills(user.skills, job.skills_required)
        
        results.append({
            "job_id": job.id,
            "job_title": job.job_title,
            "skills_required": job.skills_required,
            "match_percentage": round(score * 100, 2),
            "missing_skills": missing_skills,
            "description": job.description,
            "experience_required": job.experience_required
        })
    
    # Sort by match percentage descending
    results = sorted(results, key=lambda x: x["match_percentage"], reverse=True)
    
    return results[:top_n]
