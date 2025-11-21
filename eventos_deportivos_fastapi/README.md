# Eventos Deportivos - FastAPI + MongoDB
Proyecto ejemplo para gestionar eventos deportivos con:
- Administrador principal (acceso a todos los eventos y estadísticas)
- Administrador por evento (acceso a su evento y estadísticas)
- Usuarios que se suscriben sin login y reciben comprobante de pago (texto)

Requisitos:
- Python 3.10+
- MongoDB corriendo (uri por defecto mongodb://localhost:27017)

Instalar dependencias:
```
pip install -r requirements.txt
```

Ejecutar:
```
uvicorn app.main:app --reload
```

Crear datos iniciales (admins, ejemplo):
```
python init_data.py
```

Endpoints principales:
- POST /auth/login -> obtener token (super_admin o event_admin)
- GET /events -> listar eventos (público)
- POST /events -> crear evento (solo admin principal)
- PUT /events/{id} -> editar evento (admin principal o admin del evento)
- DELETE /events/{id} -> eliminar evento (solo admin principal)
- POST /events/{id}/subscribe -> suscribirse a evento (no-login) -> devuelve comprobante txt
- GET /admin/stats -> estadísticas globales (super admin)
- GET /admin/events/{id}/stats -> estadísticas por evento (event admin or super)

Nota: Este proyecto es un ejemplo didáctico. Para producción:
- Usar HTTPS
- Guardar secret de JWT seguro
- Integrar pasarela de pagos real (Stripe, PayPal)
- Validaciones más estrictas y manejo de errores
