from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import products, users

app = FastAPI(title="RhythmHub API")

# Let the React app (port 5173) call this API (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(products.router)


@app.get("/")
def home():
    return {"message": "RhythmHub API is running"}