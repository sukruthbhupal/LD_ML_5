from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    skills = Column(Text)
    experience = Column(Integer)
    
    recommendations = relationship("Recommendation", back_populates="user")

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_title = Column(String, index=True)
    skills_required = Column(Text)
    description = Column(Text)
    experience_required = Column(Integer, default=0)
    
    recommendations = relationship("Recommendation", back_populates="job")

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    score = Column(Float)
    
    user = relationship("User", back_populates="recommendations")
    job = relationship("Job", back_populates="recommendations")
