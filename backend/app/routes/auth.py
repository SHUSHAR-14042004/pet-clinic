from fastapi import APIRouter, HTTPException
from app.schemas.user import UserCreate, UserLogin
from app.db.database import users_collection
from app.utils.hash import hash_password, verify_password
from app.utils.jwt import create_access_token 
from app.utils.hash import verify_password  

router = APIRouter()

# ------------------ REGISTER ------------------
@router.post("/register")
def register(user: UserCreate):
    existing_user = users_collection.find_one({"email": user.email})

    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    hashed_pw = hash_password(user.password)

    users_collection.insert_one({
        "email": user.email,
        "password": hashed_pw,
        "role": user.role
    })

    return {"message": "User registered successfully"}


# ------------------ LOGIN ------------------
@router.post("/login")
def login(user: UserLogin):
    db_user = users_collection.find_one({"email": user.email})

    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_access_token({
        "sub": db_user["email"],
        "role": db_user["role"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }