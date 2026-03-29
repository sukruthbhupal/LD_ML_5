# Machine Learning Job Recommendation System

A complete end-to-end Machine Learning Job Recommendation System built with a scalable FastAPI backend and a modern UI. The ML model evaluates candidate skill sets against job requirements using Natural Language Processing (TF-IDF Vectorizer and Cosine Similarity).

## 🚀 Features

* **Recommendation Engine**: Custom NLP model filtering users using TF-IDF and Cosine Similarity.
* **Skill Gap Analysis**: Breaks down the necessary skills for a job that the user does not currently possess.
* **Experience Filter**: Filters jobs according to user experience years.
* **FastAPI Backend**: Built for speed, scaling and minimal request times.
* **Modern UI**: Dark-mode glassmorphism styling utilizing smooth transitions and micro-animations.

## 🛠 Tech Stack

* **Backend**: Python, FastAPI, SQLAlchemy, SQLite
* **Machine Learning**: Pandas, Scikit-Learn, NumPy
* **Frontend**: HTML5, CSS3, Vanilla JS
* **Data**: Synthetic CSV sample dataset

## ⚙️ Setup & Installation

1. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Go to `http://127.0.0.1:8000` in your web browser.

## 🧠 Machine Learning Engine 

When a candidate inputs their skills, the ML model handles it with the following steps:
1. **Preprocessing / Cleaning Text**: The user skills and the job skills existing in the database are transformed by case lowering, stripping spaces, and sorting unique ones.
2. **TF-IDF Vectorization**: Term Frequency-Inverse Document Frequency allows identical relevant technologies to be parsed meaningfully between candidates profiles and job records.
3. **Cosine Similarity**: Comparing similarities between multi-dimensional vectors by generating match percentage scores. The jobs are ranked by this score returning the best fit first.

## 🔌 API Endpoints
* `POST /users`: Registers or updates a user profiles.
* `GET /jobs`: See all jobs in DB.
* `POST /recommend`: Compute recommendations for user.
* `GET /recommend/{user_id}`: Fetch historic recommendations.
# LD_ML_5.1
