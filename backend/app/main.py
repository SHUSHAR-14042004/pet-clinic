from fastapi import FastAPI
from app.routes import auth
from app.routes import auth, pet
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.include_router(auth.router, prefix="/auth")
app.include_router(pet.router, prefix="/pet")
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,   # frontend URL
    allow_credentials=True,
    allow_methods=["*"],     # allow all methods (GET, POST, OPTIONS)
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth")

@app.get("/")
def read_root():
    return {"message": "Pet Clinic API is running 🚀"}

