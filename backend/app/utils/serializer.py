def serialize_mongo(doc):
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

def serialize_list(docs):
    return [serialize_mongo(doc) for doc in docs]

def serialize_doc(doc):
    doc["_id"] = str(doc["_id"])
    if "pet_id" in doc:
        doc["pet_id"] = str(doc["pet_id"])
    return doc


def serialize_list(docs):
    return [serialize_doc(doc) for doc in docs]