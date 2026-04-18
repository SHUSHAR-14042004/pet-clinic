from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")

db = client["pet_clinic"]

pets_collection = db["pets"]
users_collection = db["users"]
visits_collection = db["visits"]

