from pydantic import BaseModel

class PetCreate(BaseModel):
    name: str
    type: str
    age: int
    owner_email: str

class VisitCreate(BaseModel):
    pet_id: str
    diagnosis: str
    reason: str
    vaccination: str
    next_visit: str   # store as string (YYYY-MM-DD)