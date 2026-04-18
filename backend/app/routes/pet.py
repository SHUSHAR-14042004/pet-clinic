from fastapi import APIRouter, HTTPException, Depends
from app.db.database import pets_collection, visits_collection, users_collection
from app.schemas.pet import PetCreate, VisitCreate
from app.utils.serializer import serialize_list
from bson import ObjectId
from bson.errors import InvalidId
from app.utils.dependency import get_current_user
from datetime import datetime
from datetime import datetime, timedelta

router = APIRouter()

# ------------------ ADD PET (VET ONLY) ------------------
@router.post("/add")
def add_pet(pet: PetCreate, user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403, detail="Only vets can add pets")

    result = pets_collection.insert_one(pet.dict())
    return {"message": "Pet added", "id": str(result.inserted_id)}


# ------------------ OWNER: VIEW THEIR PETS ------------------
@router.get("/my")
def get_my_pets(user=Depends(get_current_user)):
    if user["role"] != "owner":
        raise HTTPException(status_code=403, detail="Only owners can view their pets")

    pets = list(pets_collection.find({"owner_email": user["sub"]}))
    return serialize_list(pets)


# ------------------ VET: VIEW ALL PETS ------------------
@router.get("/all")
def get_all_pets(user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403, detail="Only vets can view all pets")

    pets = list(pets_collection.find())
    return serialize_list(pets)


# ------------------ SEARCH OWNER + PETS (VET ONLY) ------------------
@router.get("/search/{email}")
def search_owner(email: str, user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403, detail="Only vets allowed")

    # Get owner details
    owner = users_collection.find_one({"email": email}, {"password": 0})

    if not owner:
        raise HTTPException(status_code=404, detail="Owner not registered")

    # Get pets using correct field
    pets = list(pets_collection.find({"owner_email": email}))

    return {
        "owner": {
            "email": owner["email"],
            "role": owner["role"]
        },
        "pets": serialize_list(pets)
    }


# ------------------ ADD VISIT (VET ONLY) ------------------
@router.post("/visit")
def add_visit(data: VisitCreate, user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403)

    visit = {
        "pet_id": data.pet_id,
        "diagnosis": data.diagnosis,
        "reason": data.reason,
        "vaccination": data.vaccination,
        "next_visit": data.next_visit,
        "created_at": datetime.utcnow()
    }

    visits_collection.insert_one(visit)

    return {"message": "Visit added"}

# ------------------ GET VISIT HISTORY ------------------
@router.get("/history/{pet_id}")
def get_history(pet_id: str, user=Depends(get_current_user)):

    # Validate ObjectId
    try:
        obj_id = ObjectId(pet_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid pet ID")

    # OWNER: verify ownership
    if user["role"] == "owner":
        pet = pets_collection.find_one({"_id": obj_id})

        if not pet or pet["owner_email"] != user["sub"]:
            raise HTTPException(status_code=403, detail="Not authorized")

    # Fetch visit history
    visits = list(visits_collection.find({"pet_id": pet_id}))

    if not visits:
        raise HTTPException(status_code=404, detail="No visit history found")

    return serialize_list(visits)


@router.get("/reminders")
def get_reminders(user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403)

    today = datetime.utcnow().date()
    next_7_days = today + timedelta(days=7)

    visits = list(visits_collection.find())

    reminders = []

    for v in visits:
        if "next_visit" in v:
            visit_date = datetime.strptime(v["next_visit"], "%Y-%m-%d").date()

            if today <= visit_date <= next_7_days:
                reminders.append(v)

    return serialize_list(reminders)

@router.get("/analytics")
def get_analytics(user=Depends(get_current_user)):
    if user["role"] != "vet":
        raise HTTPException(status_code=403)

    total_pets = pets_collection.count_documents({})
    total_visits = visits_collection.count_documents({})

    vaccinations = visits_collection.count_documents({
        "vaccination": {"$ne": ""}
    })

    return {
        "total_pets": total_pets,
        "total_visits": total_visits,
        "vaccinations_done": vaccinations
    }