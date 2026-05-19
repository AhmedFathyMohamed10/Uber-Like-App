# RideEG — Multi-Tenant Ride-Hailing Platform

## Project Structure

```
rideg-platform/
├── project/     ← Django backend (SaaS, multi-tenant, REST + WebSocket)
└── mobile/      ← Flutter app (Rider + Driver)
```

---

## Backend (`project/`)

### Tech Stack
- Django 4.2 + DRF
- django-tenants (schema-based PostgreSQL isolation)
- Django Channels 4 + Daphne (WebSockets)
- djangorestframework-simplejwt (JWT auth)
- PostgreSQL (required by django-tenants)

### Quick Start

```bash
cd project

# 1. Create virtualenv & install
python3 -m venv venv
source venv/bin/activate
pip install -r requirements/base.txt

# 2. Copy env
cp .env.example .env
# Edit .env with your DB settings

# 3. Setup PostgreSQL
createdb rideg_db
createuser rideg --password

# 4. Run migrations & seed
python manage.py migrate_schemas --shared
python manage.py seed

# 5. Start server
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Super Admin | admin@rideg.com | admin123 |
| Rider | rider@rideg.com | rider123 |
| Driver | driver@rideg.com | driver123 |

### API Endpoints

#### Auth
```bash
# Register
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"test123","full_name":"Test User","role":"RIDER"}'

# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"rider@rideg.com","password":"rider123"}'

# Verify OTP
curl -X POST http://localhost:8000/api/auth/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","otp_code":"123456"}'
```

#### Rides
```bash
TOKEN="<your_jwt_token>"

# Request a ride
curl -X POST http://localhost:8000/api/rides/request/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"pickup_address":"Downtown","pickup_lat":30.0444,"pickup_lng":31.2357,"dropoff_address":"Giza","dropoff_lat":30.0131,"dropoff_lng":31.2089}'

# Get active ride
curl http://localhost:8000/api/rides/active/ \
  -H "Authorization: Bearer $TOKEN"

# Accept ride (driver)
curl -X PATCH http://localhost:8000/api/rides/{id}/status/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"ACCEPTED"}'
```

#### Drivers
```bash
# Go online
curl -X PATCH http://localhost:8000/api/drivers/status/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"is_online":true}'

# Nearby drivers
curl "http://localhost:8000/api/drivers/nearby/?lat=30.0444&lng=31.2357&type=ECONOMY" \
  -H "Authorization: Bearer $TOKEN"
```

### WebSocket Endpoints

```bash
# Driver location broadcast
wscat -c "ws://localhost:8000/ws/driver/1/location/?token=$TOKEN"

# Ride tracking (rider)
wscat -c "ws://localhost:8000/ws/ride/{ride_id}/track/?token=$TOKEN"

# Ride events (rider + driver)
wscat -c "ws://localhost:8000/ws/ride/{ride_id}/events/?token=$TOKEN"

# Notifications
wscat -c "ws://localhost:8000/ws/notifications/?token=$TOKEN"
```

### Multi-Tenancy

Each tenant gets its own PostgreSQL schema:
- `public` schema: Tenant registry, superadmin
- Tenant schema (e.g. `demo`): All app data (users, rides, etc.)

Tenants are identified by subdomain: `cairo.rideg.com`, `alex.rideg.com`
For local dev, use `localhost` which maps to the demo tenant.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | (required) | Django secret key |
| `DEBUG` | True | Debug mode |
| `DB_NAME` | rideg_db | Database name |
| `DB_USER` | rideg | Database user |
| `DB_PASSWORD` | rideg_pass | Database password |
| `DB_HOST` | localhost | Database host |
| `DB_PORT` | 5432 | Database port |
| `ALLOWED_HOSTS` | localhost,127.0.0.1 | Allowed hosts |
| `CORS_ALLOWED_ORIGINS` | http://localhost:3000,http://localhost:8000 | CORS origins |

---

## Mobile (`mobile/`)

### Tech Stack
- Flutter + Dart
- Riverpod (state management)
- go_router (navigation)
- Dio (HTTP client)
- flutter_map + OpenStreetMap (maps, no API key needed)
- flutter_secure_storage (token storage)

### Quick Start

```bash
cd mobile

# 1. Install dependencies
flutter pub get

# 2. Configure .env
cp .env.example .env
# Edit with your backend URL

# 3. Run on emulator
flutter run

# For Android emulator, the default BASE_URL points to host machine:
# BASE_URL=http://10.0.2.2:8080/api
# WS_URL=ws://10.0.2.2:8080/ws
```

### Features
- Rider: Register/Login (OTP), Map with nearby drivers, Request ride, Live tracking
- Driver: Online/Offline toggle, Accept rides, Send location via WebSocket
- Wallet: Balance, Top-up, Transaction history
- Ratings: Post-trip rating with stars
- Promotions: Promo codes, Referral system
- Support: FAQ, Ticket submission

### Screens

| Screen | Route | Role |
|--------|-------|------|
| Splash | `/splash` | All |
| Login | `/login` | All |
| Register | `/register` | All |
| Rider Home | `/home` | Rider |
| Driver Home | `/driver-home` | Driver |
| Ride Request | `/ride-request` | Rider |
| Ride Tracking | `/ride-tracking` | Both |
| Wallet | `/wallet` | All |
| History | `/history` | All |
| Profile | `/profile` | All |
| Notifications | `/notifications` | All |
| Promotions | `/promos` | All |
| Support | `/support` | All |

### API Contract

- Base URL: `http://10.0.2.2:8080/api/` (Android emulator) or `http://localhost:8000/api/`
- Auth: `Authorization: Bearer {access_token}`
- Tenant header: `X-Tenant-Domain: {domain}`

All API calls go through `ApiClient` in `core/network/api_client.dart`.
Never call Dio directly from UI code.
