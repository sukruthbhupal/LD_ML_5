import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from . import models

def load_initial_jobs(db: Session, csv_path: str = "data/jobs.csv"):
    existing_jobs = db.query(models.Job).first()
    if not existing_jobs:
        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            job = models.Job(
                job_title=row["job_title"],
                skills_required=row["skills_required"],
                description=row["description"],
                experience_required=int(row["experience_required"]) if not pd.isna(row["experience_required"]) else 0
            )
            db.add(job)
        db.commit()

def clean_skills(skills_str: str) -> str:
    if not skills_str:
         return ""
    # Normalize skills to lowercase and strip spaces
    skills_list = [s.strip().lower() for s in str(skills_str).split(",") if s.strip()]
    # Remove duplicates but keep order via set and sort
    unique_skills = sorted(list(set(skills_list)))
    return " ".join(unique_skills)

def extract_missing_skills(user_skills_str: str, job_skills_str: str) -> list:
    user_skills = set(s.strip().lower() for s in str(user_skills_str).split(",") if s.strip())
    job_skills = set(s.strip().lower() for s in str(job_skills_str).split(",") if s.strip())
    missing = job_skills - user_skills
    # Original formatting might be lost, so we title-case missing skills for display
    return [s.title() for s in missing]
