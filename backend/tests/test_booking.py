"""Integration tests use a separate PostgreSQL database, never the demo data."""
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import psycopg
from psycopg import sql
import pytest
from fastapi.testclient import TestClient

TEST_URL = os.getenv('MENTORA_TEST_DATABASE_URL', 'postgresql://postgres@127.0.0.1:55439/mentora_pa3_test')
if not TEST_URL.endswith('/mentora_pa3_test'):
    raise RuntimeError('Refusing to reset a database other than mentora_pa3_test')
os.environ['DATABASE_URL'] = TEST_URL
os.environ['MENTORA_DEMO_AUTH'] = '1'
import app as module

@pytest.fixture(scope='session', autouse=True)
def database():
    with psycopg.connect(TEST_URL.rsplit('/', 1)[0] + '/postgres', autocommit=True) as conn:
        if not conn.execute('SELECT 1 FROM pg_database WHERE datname=%s', ('mentora_pa3_test',)).fetchone():
            conn.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier('mentora_pa3_test')))

@pytest.fixture()
def client(database):
    module.DATABASE_URL = TEST_URL
    module.DEMO_AUTH = True
    module.initialize()
    with module.db() as conn:
        conn.execute('TRUNCATE bookings, slots, sessions CASCADE')
    module.initialize()
    with TestClient(module.app) as c:
        yield c

def login(client, user='learner-tri'):
    assert client.post('/api/demo/login', json={'user_id': user}).status_code == 200

def first_slot(client):
    return client.get('/api/slots').json()[0]['id']

def book(client):
    slot = first_slot(client)
    assert client.post(f'/api/slots/{slot}/hold').status_code == 200
    response = client.post('/api/bookings', json={'slot_id': slot, 'topic': 'AVL tree rotations', 'notes': 'Explain double rotations.'})
    assert response.status_code == 201, response.text
    return slot, response.json()['id']

def test_authentication_required(client):
    for path in ['/api/me','/api/slots','/api/bookings']:
        assert client.get(path).status_code == 401

def test_real_persistence_and_calendar(client):
    login(client)
    slot, booking_id = book(client)
    rows = client.get('/api/bookings').json()
    assert rows[0]['id'] == booking_id
    with module.db() as conn:
        assert conn.execute('SELECT status FROM bookings WHERE id=%s', (booking_id,)).fetchone()['status'] == 'confirmed'
    # New app/client, same saved HTTP-only cookie; no process-local booking state.
    with TestClient(module.app) as restarted:
        restarted.cookies.update(client.cookies)
        assert restarted.get('/api/bookings').json()[0]['id'] == booking_id
    calendar = client.get(f'/api/bookings/{booking_id}/calendar')
    assert calendar.status_code == 200 and 'BEGIN:VEVENT' in calendar.text
    assert 'DTSTART:' in calendar.text and 'Content-Disposition' in calendar.headers
    assert next(s for s in client.get('/api/slots').json() if s['id'] == slot)['state'] == 'booked'

def test_ownership_and_cancellation(client):
    login(client)
    slot, booking_id = book(client)
    login(client, 'learner-minh')
    assert client.get('/api/bookings').json() == []
    assert client.post(f'/api/bookings/{booking_id}/cancel').status_code == 404
    assert client.get(f'/api/bookings/{booking_id}/calendar').status_code == 404
    login(client, 'mentor-hao')
    assert len(client.get('/api/bookings').json()) == 1
    assert client.post(f'/api/bookings/{booking_id}/cancel').status_code == 403
    login(client)
    assert client.post(f'/api/bookings/{booking_id}/cancel').status_code == 200
    assert client.post(f'/api/bookings/{booking_id}/cancel').status_code == 200
    assert client.get(f'/api/bookings/{booking_id}/calendar').status_code == 404
    assert next(s for s in client.get('/api/slots').json() if s['id'] == slot)['state'] == 'available'
    login(client, 'learner-minh')
    assert client.post(f'/api/slots/{slot}/hold').status_code == 200
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': 'Rebook after cancellation'}).status_code == 201

def test_foreign_hold_is_private_and_protected(client):
    login(client)
    slot = first_slot(client)
    assert client.post(f'/api/slots/{slot}/hold').status_code == 200
    login(client, 'learner-minh')
    row = next(s for s in client.get('/api/slots').json() if s['id'] == slot)
    assert row['state'] == 'held' and row['held_until'] is None and 'held_by' not in row
    assert client.post(f'/api/slots/{slot}/hold').status_code == 409
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': 'Steal slot'}).status_code == 409

def test_expired_hold_cannot_confirm_and_can_be_reclaimed(client):
    login(client)
    slot = first_slot(client)
    client.post(f'/api/slots/{slot}/hold')
    with module.db() as conn:
        conn.execute("UPDATE slots SET held_until=now()-interval '1 second' WHERE id=%s", (slot,))
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': 'Too late'}).status_code == 409
    login(client, 'learner-minh')
    assert client.post(f'/api/slots/{slot}/hold').status_code == 200

@pytest.mark.parametrize('topic', ['', '  ', 'ab', 'x' * 161])
def test_invalid_topic_rejected(client, topic):
    login(client)
    slot = first_slot(client)
    client.post(f'/api/slots/{slot}/hold')
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': topic}).status_code == 422
    assert client.get('/api/bookings').json() == []

def test_cannot_book_without_hold_or_nonexistent_slot(client):
    login(client)
    slot = first_slot(client)
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': 'No hold'}).status_code == 409
    assert client.post('/api/bookings', json={'slot_id': 'missing', 'topic': 'Missing slot'}).status_code == 404

def test_mentor_publishes_and_overlap_rejected(client):
    login(client)
    start = (datetime.now(timezone.utc) + timedelta(days=20)).replace(microsecond=0).isoformat()
    payload = {'starts_at': start, 'duration_minutes': 60}
    assert client.post('/api/slots', json=payload).status_code == 403
    login(client, 'mentor-hao')
    assert client.post('/api/slots', json=payload).status_code == 201
    assert client.post('/api/slots', json=payload).status_code == 409
    assert client.post('/api/slots', json={'starts_at': '2020-01-01T00:00:00Z'}).status_code == 422
    assert client.post('/api/slots', json={'starts_at': start, 'duration_minutes': 10}).status_code == 422
    slot = first_slot(client)
    assert client.post(f'/api/slots/{slot}/hold').status_code == 403
    assert client.post('/api/bookings', json={'slot_id': slot, 'topic': 'Mentor cannot book'}).status_code == 403

def test_concurrent_holds_have_one_winner(client):
    login(client)
    slot = first_slot(client)
    with TestClient(module.app) as other:
        login(other, 'learner-minh')
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda c: c.post(f'/api/slots/{slot}/hold').status_code, [client, other]))
        assert sorted(results) == [200, 409]

def test_concurrent_confirmation_saves_one_booking(client):
    login(client)
    slot = first_slot(client)
    client.post(f'/api/slots/{slot}/hold')
    with TestClient(module.app) as other:
        other.cookies.update(client.cookies)
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda c: c.post('/api/bookings', json={'slot_id': slot, 'topic': 'Race condition'}).status_code, [client, other]))
    assert sorted(results) == [201, 409]
    assert len(client.get('/api/bookings').json()) == 1

def test_rls_denies_cross_user_rows_directly(client):
    login(client)
    book(client)
    with module.participant_db({'id': 'learner-minh'}) as conn:
        assert conn.execute('SELECT * FROM bookings').fetchall() == []
    with module.participant_db({'id': 'learner-tri'}) as conn:
        assert len(conn.execute('SELECT * FROM bookings').fetchall()) == 1

def test_logout_and_invalid_identity(client):
    assert client.post('/api/demo/login', json={'user_id': 'anyone'}).status_code == 403
    login(client)
    cookie = client.cookies.get('mentora_session')
    assert 'httponly' in client.post('/api/demo/login', json={'user_id': 'learner-tri'}).headers['set-cookie'].lower()
    current = client.cookies.get('mentora_session')
    assert client.post('/api/logout').status_code == 200
    assert client.get('/api/me').status_code == 401
    client.cookies.set('mentora_session', current)
    assert client.get('/api/me').status_code == 401
    client.cookies.set('mentora_session', cookie)
    # Earlier session remains valid; the logged-out current session is revoked.
    assert client.get('/api/me').status_code == 200

def test_foreign_origin_rejected(client):
    assert client.post('/api/demo/login', json={'user_id': 'learner-tri'}, headers={'Origin': 'https://example.org'}).status_code == 403

def test_demo_login_disabled(client):
    module.DEMO_AUTH = False
    try:
        assert client.get('/api/demo/accounts').status_code == 404
        assert client.post('/api/demo/login', json={'user_id': 'learner-tri'}).status_code == 403
    finally:
        module.DEMO_AUTH = True
