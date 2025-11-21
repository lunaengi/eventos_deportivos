from bson import ObjectId
from .database import db
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# Admin helpers
async def get_admin_by_username(username: str):
    return await db['admins'].find_one({'username':username})

async def verify_admin(username: str, password: str):
    admin = await get_admin_by_username(username)
    if not admin:
        return None
    if not pwd_context.verify(password, admin['password']):
        return None
    # convert ObjectId to str when needed
    admin['_id'] = str(admin['_id'])
    return admin

# Events CRUD
async def create_event(data: dict):
    res = await db['events'].insert_one(data)
    return await db['events'].find_one({'_id': res.inserted_id})

async def list_events():
    cursor = db['events'].find()
    return await cursor.to_list(length=100)

async def get_event(event_id: str):
    return await db['events'].find_one({'_id': ObjectId(event_id)})

async def update_event(event_id: str, data: dict):
    await db['events'].update_one({'_id': ObjectId(event_id)}, {'$set': data})
    return await get_event(event_id)

async def delete_event(event_id: str):
    await db['events'].delete_one({'_id': ObjectId(event_id)})
    # also delete subscriptions for that event
    await db['subscriptions'].delete_many({'event_id': event_id})
    return True

# Subscriptions
async def create_subscription(event_id: str, sub: dict):
    doc = sub.copy()
    doc.update({'event_id': event_id})
    res = await db['subscriptions'].insert_one(doc)
    return await db['subscriptions'].find_one({'_id': res.inserted_id})

async def count_subscriptions(event_id: str = None):
    if event_id:
        return await db['subscriptions'].count_documents({'event_id': event_id})
    return await db['subscriptions'].count_documents({})
