# Script para crear administradores de ejemplo en MongoDB
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
import os

MONGO_URI = os.getenv('MONGO_URI','mongodb+srv://lunavaldelamarbernal_db_user:p0HnsUyB0PXIg8GK@cluster0.zzsggb7.mongodb.net/?appName=Cluster0')
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def main():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client['eventosdb']
    admins = db['admins']
    await admins.delete_many({})
    await admins.insert_many([
        {
            "username":"superadmin",
            "password": "superpassword",
            "role":"super"
        },
        {
            "username":"eventadmin1",
            "password": "eventpass",
            "role":"event",
            "event_id": None  # asignar luego al crear evento o editar manualmente
        }
    ])
    print('Admins creados: superadmin / eventadmin1 (contrasenas en el script).')
    await client.close()

if __name__ == '__main__':
    asyncio.run(main())
