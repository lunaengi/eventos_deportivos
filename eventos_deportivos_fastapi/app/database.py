from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URI = os.getenv('MONGO_URI','mongodb+srv://lunavaldelamarbernal_db_user:p0HnsUyB0PXIg8GK@cluster0.zzsggb7.mongodb.net/?appName=Cluster0')
client = AsyncIOMotorClient(MONGO_URI)
db = client['eventosdb']
