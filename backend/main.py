from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from routes import volunteers, walkers, dogs, walks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Dog Walking App API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(volunteers.router)
app.include_router(walkers.router)
app.include_router(dogs.router)
app.include_router(walks.router)


@app.get("/")
def root():
    return {"message": "Dog Walking App API"}


# cd backend
# pip install -r requirements.txt
# python -m uvicorn main:app --reload
