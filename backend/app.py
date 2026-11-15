"""Local booking and learning rehearsal. Demo authentication is deliberately opt-in."""
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import os
from pathlib import Path
import secrets
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row
from fastapi import Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field, field_validator

from learning_api import learning_router
from learning_repository import LearningRepository
from learning_service import LearningService

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres@127.0.0.1:55439/mentora')
DEMO_AUTH = os.getenv('MENTORA_DEMO_AUTH', '0') == '1'
ACCOUNTS = [('learner-tri', 'Anh Tri (demo)', 'learner'), ('learner-minh', 'Minh Tran (demo)', 'learner'), ('mentor-hao', 'Hao Lam (demo)', 'mentor')]

@contextmanager
def db():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=5) as conn:
        yield conn


def initialize():
    with db() as conn:
        conn.execute(Path(__file__).with_name('schema.sql').read_text())
        conn.execute((Path(__file__).parent / 'migrations/002_learning.sql').read_text())
        if not DEMO_AUTH:
            return
        for account in ACCOUNTS:
            conn.execute('INSERT INTO users VALUES (%s,%s,%s) ON CONFLICT DO NOTHING', account)
        conn.execute("""INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
                VALUES ('mentor-hao','Synthetic mentor for data structures and AVL tree revision.',ARRAY['cs162'],ARRAY['computer science'],'university',true) ON CONFLICT DO NOTHING""")
        # Seed one stable future demo week only when the database is empty.
        if not conn.execute('SELECT 1 FROM slots LIMIT 1').fetchone():
            day = (datetime.now(timezone.utc) + timedelta(days=2)).replace(hour=7, minute=0, second=0, microsecond=0)
            for d in range(3):
                for hour in [0, 2, 4]:
                    start = day + timedelta(days=d, hours=hour)
                    conn.execute('INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)', (str(uuid4()), 'mentor-hao', start, start + timedelta(hours=1)))

@asynccontextmanager
async def lifespan(app):
    initialize()
    yield

app = FastAPI(title='Mentora — Booking and Learning', version='0.2.0', lifespan=lifespan)

@app.middleware('http')
async def private_responses(request: Request, call_next):
    # JSON POST requests are not cross-origin simple requests; reject explicit foreign origins.
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        origin = request.headers.get('origin')
        allowed = os.getenv('MENTORA_ORIGIN', 'http://127.0.0.1:3039')
        if origin and origin not in (allowed, 'http://localhost:3039'):
            return Response('Origin not allowed', status_code=403)
    response = await call_next(request)
    response.headers['Cache-Control'] = 'no-store'
    return response


def current_user(mentora_session: str | None = Cookie(default=None)):
    if not mentora_session:
        raise HTTPException(401, 'Select a demo account to continue.')
    with db() as conn:
        user = conn.execute('SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=%s AND s.expires_at>now()', (hashlib.sha256(mentora_session.encode()).hexdigest(),)).fetchone()
    if not user:
        raise HTTPException(401, 'Your session expired. Select your account again.')
    return user

@contextmanager
def participant_db(user):
    with db() as conn:
        conn.execute('SET LOCAL ROLE mentora_app')
        conn.execute("SELECT set_config('mentora.user_id', %s, true)", (user['id'],))
        yield conn


def require_role(user, role):
    if user['role'] != role:
        raise HTTPException(403, f'Only {role}s can perform this action.')

class Login(BaseModel):
    user_id: str

class BookingInput(BaseModel):
    slot_id: str
    topic: str = Field(min_length=3, max_length=160)
    notes: str = Field(default='', max_length=2000)

    @field_validator('topic')
    @classmethod
    def valid_topic(cls, value):
        value = value.strip()
        if len(value) < 3:
            raise ValueError('Enter a topic of at least 3 characters.')
        return value

class SlotInput(BaseModel):
    starts_at: datetime
    duration_minutes: int = Field(default=60, ge=30, le=120)

    @field_validator('starts_at')
    @classmethod
    def future_date(cls, value):
        if value.tzinfo is None or value <= datetime.now(timezone.utc):
            raise ValueError('Choose a future time including a timezone.')
        return value

@app.get('/api/health')
def health():
    with db() as conn:
        conn.execute('SELECT 1')
    return {'status': 'ok', 'database': 'PostgreSQL', 'demo_auth': DEMO_AUTH}

@app.get('/api/demo/accounts')
def accounts():
    if not DEMO_AUTH:
        raise HTTPException(404)
    return [{'id': a[0], 'name': a[1], 'role': a[2]} for a in ACCOUNTS]

@app.post('/api/demo/login')
def login(body: Login, response: Response):
    if not DEMO_AUTH or body.user_id not in [a[0] for a in ACCOUNTS]:
        raise HTTPException(403, 'Demo authentication is disabled or account is invalid.')
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute('DELETE FROM sessions WHERE expires_at <= now()')
        conn.execute('INSERT INTO sessions VALUES (%s,%s,now()+interval \'8 hours\')', (hashlib.sha256(token.encode()).hexdigest(), body.user_id))
    response.set_cookie('mentora_session', token, httponly=True, samesite='strict', max_age=28800, secure=not DEMO_AUTH, path='/')
    return {'ok': True}

@app.post('/api/logout')
def logout(response: Response, mentora_session: str | None = Cookie(default=None)):
    if mentora_session:
        with db() as conn:
            conn.execute('DELETE FROM sessions WHERE token_hash=%s', (hashlib.sha256(mentora_session.encode()).hexdigest(),))
    response.delete_cookie('mentora_session', path='/')
    return {'ok': True}

@app.get('/api/me')
def me(user=Depends(current_user)):
    return user

@app.get('/api/slots')
def slots(user=Depends(current_user)):
    with db() as conn:
        return conn.execute('''SELECT s.id, s.mentor_id, u.name AS mentor_name, s.starts_at, s.ends_at,
        CASE WHEN EXISTS(SELECT 1 FROM bookings b WHERE b.slot_id=s.id AND b.status='confirmed') THEN 'booked'
        WHEN s.held_until>now() AND s.held_by=%s THEN 'held_by_you'
        WHEN s.held_until>now() THEN 'held' ELSE 'available' END AS state,
        CASE WHEN s.held_by=%s AND s.held_until>now() THEN s.held_until ELSE NULL END AS held_until
        FROM slots s JOIN users u ON u.id=s.mentor_id WHERE s.starts_at>now() ORDER BY s.starts_at''', (user['id'], user['id'])).fetchall()

@app.post('/api/slots', status_code=201)
def add_slot(body: SlotInput, user=Depends(current_user)):
    require_role(user, 'mentor')
    slot_id = str(uuid4())
    try:
        with db() as conn:
            conn.execute('INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)', (slot_id, user['id'], body.starts_at, body.starts_at + timedelta(minutes=body.duration_minutes)))
    except psycopg.errors.ExclusionViolation:
        raise HTTPException(409, 'This time overlaps your existing availability.')
    return {'id': slot_id}

@app.post('/api/slots/{slot_id}/hold')
def hold(slot_id: str, user=Depends(current_user)):
    require_role(user, 'learner')
    with db() as conn:
        slot = conn.execute('SELECT *, now() AS db_now FROM slots WHERE id=%s FOR UPDATE', (slot_id,)).fetchone()
        if not slot or slot['starts_at'] <= slot['db_now']:
            raise HTTPException(404, 'This slot is unavailable.')
        if conn.execute("SELECT 1 FROM bookings WHERE slot_id=%s AND status='confirmed'", (slot_id,)).fetchone():
            raise HTTPException(409, 'This slot was just booked. Choose another time.')
        if slot['held_until'] and slot['held_until'] > slot['db_now'] and slot['held_by'] != user['id']:
            raise HTTPException(409, 'Another learner is holding this slot. Choose another time.')
        # A hold is private to its learner and expires using database time.
        result = conn.execute("UPDATE slots SET held_by=%s, held_until=now()+interval '10 minutes' WHERE id=%s RETURNING held_until", (user['id'], slot_id)).fetchone()
        return {'slot_id': slot_id, **result}

@app.post('/api/bookings', status_code=201)
def confirm(body: BookingInput, user=Depends(current_user)):
    require_role(user, 'learner')
    with db() as conn:
        slot = conn.execute('SELECT *, now() AS db_now FROM slots WHERE id=%s FOR UPDATE', (body.slot_id,)).fetchone()
        if not slot:
            raise HTTPException(404, 'Slot not found.')
        if slot['starts_at'] <= slot['db_now'] or slot['held_by'] != user['id'] or not slot['held_until'] or slot['held_until'] <= slot['db_now']:
            raise HTTPException(409, 'Your hold expired or is not yours. Select the slot again.')
        if conn.execute("SELECT 1 FROM bookings WHERE slot_id=%s AND status='confirmed'", (body.slot_id,)).fetchone():
            raise HTTPException(409, 'This slot was just booked.')
        booking_id = str(uuid4())
        conn.execute('SET LOCAL ROLE mentora_app')
        conn.execute("SELECT set_config('mentora.user_id', %s, true)", (user['id'],))
        conn.execute('INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic,notes) VALUES (%s,%s,%s,%s,%s,%s)', (booking_id, body.slot_id, user['id'], slot['mentor_id'], body.topic, body.notes))
        conn.execute('RESET ROLE')
        conn.execute('UPDATE slots SET held_by=NULL, held_until=NULL WHERE id=%s', (body.slot_id,))
        workspace = LearningRepository(conn).ensure_workspace(booking_id)
        return {'id': booking_id, 'status': 'confirmed', 'workspace_id': workspace['id']}

@app.get('/api/bookings')
def bookings(user=Depends(current_user)):
    with participant_db(user) as conn:
        return conn.execute('''SELECT b.*, s.starts_at, s.ends_at, u.name AS mentor_name, l.name AS learner_name
        FROM bookings b JOIN slots s ON s.id=b.slot_id JOIN users u ON u.id=b.mentor_id
        JOIN users l ON l.id=b.learner_id ORDER BY s.starts_at, b.created_at''').fetchall()

@app.post('/api/bookings/{booking_id}/cancel')
def cancel(booking_id: str, user=Depends(current_user)):
    require_role(user, 'learner')
    # Lock order: slot, then booking (the same order as confirmation).
    with participant_db(user) as conn:
        item = conn.execute('SELECT * FROM bookings WHERE id=%s', (booking_id,)).fetchone()
    if not item or item['learner_id'] != user['id']:
        raise HTTPException(404, 'Booking not found.')
    with db() as conn:
        slot = conn.execute('SELECT *, now() AS db_now FROM slots WHERE id=%s FOR UPDATE', (item['slot_id'],)).fetchone()
        if slot['starts_at'] <= slot['db_now']:
            raise HTTPException(409, 'Past sessions cannot be cancelled.')
        conn.execute('SELECT id FROM bookings WHERE id=%s FOR UPDATE', (booking_id,))
        if conn.execute('SELECT 1 FROM workspaces WHERE booking_id=%s AND completed_at IS NOT NULL', (booking_id,)).fetchone():
            raise HTTPException(409, 'Completed sessions cannot be cancelled.')
        conn.execute('SET LOCAL ROLE mentora_app')
        conn.execute("SELECT set_config('mentora.user_id', %s, true)", (user['id'],))
        conn.execute("UPDATE bookings SET status='cancelled' WHERE id=%s AND learner_id=%s", (booking_id, user['id']))
    return {'id': booking_id, 'status': 'cancelled'}

@app.get('/api/bookings/{booking_id}/calendar')
def calendar(booking_id: str, user=Depends(current_user)):
    with participant_db(user) as conn:
        item = conn.execute('SELECT b.id,s.starts_at,s.ends_at FROM bookings b JOIN slots s ON s.id=b.slot_id WHERE b.id=%s AND b.status=\'confirmed\'', (booking_id,)).fetchone()
    if not item:
        raise HTTPException(404, 'Confirmed booking not found.')
    fmt = lambda d: d.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    content = '\r\n'.join(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Mentora//PA3//EN','BEGIN:VEVENT',f'UID:{item["id"]}@mentora.local',f'DTSTAMP:{fmt(datetime.now(timezone.utc))}',f'DTSTART:{fmt(item["starts_at"])}',f'DTEND:{fmt(item["ends_at"])}','SUMMARY:Mentora peer mentoring session','END:VEVENT','END:VCALENDAR',''])
    return PlainTextResponse(content, media_type='text/calendar', headers={'Content-Disposition': 'attachment; filename="mentora-session.ics"'})


learning = LearningService(db)
app.include_router(learning_router(learning, current_user))
