from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from . import models, database, routes, utils


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    # Create all tables
    models.Base.metadata.create_all(bind=database.engine)
    # Seed initial job data from CSV if the DB is empty
    db = database.SessionLocal()
    try:
        utils.load_initial_jobs(db)
    finally:
        db.close()
    yield
    # --- shutdown (add cleanup here if needed) ---


app = FastAPI(title="Job Recommendation System", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(routes.router)
