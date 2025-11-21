from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import FileResponse
from bson import ObjectId
from . import crud, auth, database
from .models import EventCreate, SubscriptionCreate, AdminLogin
from typing import Optional
import tempfile, os, json

app = FastAPI(title='Eventos Deportivos API')

def get_current_admin(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(401, 'Missing Authorization header')
    token = authorization.split(' ')[-1]
    payload = auth.verify_token(token)
    if not payload:
        raise HTTPException(401, 'Invalid token')
    return payload

@app.post('/auth/login')
async def login(body: AdminLogin):
    admin = await crud.verify_admin(body.username, body.password)
    if not admin:
        raise HTTPException(401, 'Invalid credentials')
    # payload: role and optionally event_id
    payload = {'username': admin['username'], 'role': admin.get('role','super')}
    if admin.get('role') == 'event':
        # event admin must have event_id assigned in DB
        if admin.get('event_id'):
            payload['event_id'] = admin.get('event_id')
    token = auth.create_access_token(payload)
    return {'access_token': token, 'token_type':'bearer'}

# Public: listar eventos
@app.get('/events')
async def list_events():
    events = await crud.list_events()
    for e in events:
        e['_id'] = str(e['_id'])
    return events

# Crear evento (solo super admin)
@app.post('/events')
async def create_event(event: EventCreate, current=Depends(get_current_admin)):
    if current.get('role') != 'super':
        raise HTTPException(403, 'Only super admin can create events')
    doc = event.dict()
    created = await crud.create_event(doc)
    created['_id'] = str(created['_id'])
    return created

# Editar evento (super admin o event admin del evento)
@app.put('/events/{event_id}')
async def edit_event(event_id: str, event: EventCreate, current=Depends(get_current_admin)):
    payload = current
    # allow if super OR event admin assigned to this event
    if payload.get('role') == 'event' and payload.get('event_id') != event_id and payload.get('role') != 'super':
        raise HTTPException(403, 'Not allowed')
    updated = await crud.update_event(event_id, event.dict())
    if not updated:
        raise HTTPException(404, 'Event not found')
    updated['_id'] = str(updated['_id'])
    return updated

# Delete event (only super)
@app.delete('/events/{event_id}')
async def delete_event(event_id: str, current=Depends(get_current_admin)):
    if current.get('role') != 'super':
        raise HTTPException(403, 'Only super admin can delete events')
    await crud.delete_event(event_id)
    return {'status':'deleted'}

# Subscribe (no login) -> returns a simple comprobante text file
@app.post('/events/{event_id}/subscribe')
async def subscribe(event_id: str, body: SubscriptionCreate):
    event = await crud.get_event(event_id)
    if not event:
        raise HTTPException(404, 'Event not found')
    sub = await crud.create_subscription(event_id, body.dict())
    # generate a simple receipt file
    content = f"""Comprobante de inscripción
Evento: {event.get('title')}
Participante: {body.full_name}
Email: {body.email}
Telefono: {body.phone}
ID Suscripción: {str(sub.get('_id'))}
"""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.txt')
    tmp.write(content.encode('utf-8'))
    tmp.close()
    return FileResponse(tmp.name, media_type='text/plain', filename=f'comprobante_{sub.get("_id")}.txt')

# Stats for super admin (global)
@app.get('/admin/stats')
async def stats(current=Depends(get_current_admin)):
    if current.get('role') != 'super':
        raise HTTPException(403, 'Only super admin can access global stats')
    total_events = await database.db['events'].count_documents({})
    total_subs = await database.db['subscriptions'].count_documents({})
    return {'total_events': total_events, 'total_subscriptions': total_subs}

# Stats for specific event
@app.get('/admin/events/{event_id}/stats')
async def event_stats(event_id: str, current=Depends(get_current_admin)):
    # super admin can view any. event admin only their event.
    if current.get('role') == 'event' and current.get('event_id') != event_id and current.get('role') != 'super':
        raise HTTPException(403, 'Not allowed')
    count = await database.db['subscriptions'].count_documents({'event_id': event_id})
    return {'event_id': event_id, 'subscriptions': count}
