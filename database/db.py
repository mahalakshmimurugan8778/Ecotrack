import sqlite3
import hashlib
import hmac
import secrets
from datetime import datetime

DB_NAME = "ecotrack.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def _add_user_column(table):
    con = connect_db()
    cur = con.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cur.fetchall()]
    if "user_id" not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER")
    con.commit()
    con.close()

def create_table():
    con = connect_db()
    con.execute("""CREATE TABLE IF NOT EXISTS transport (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        vehicle TEXT, distance REAL, emissions REAL, travel_date TEXT)""")
    con.commit(); con.close()

def save_transport(user_id, vehicle, distance, emissions):
    con = connect_db()
    con.execute("""INSERT INTO transport
        (user_id, vehicle, distance, emissions, travel_date)
        VALUES (?, ?, ?, ?, ?)""",
        (user_id, vehicle, distance, emissions, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    con.commit(); con.close()

def get_transport_history(user_id):
    con = connect_db()
    rows = con.execute("""SELECT id, vehicle, distance, emissions, travel_date
        FROM transport WHERE user_id=? ORDER BY id DESC""", (user_id,)).fetchall()
    con.close(); return rows

def create_electricity_table():
    con = connect_db()
    con.execute("""CREATE TABLE IF NOT EXISTS electricity (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        units REAL, emissions REAL, record_date TEXT)""")
    con.commit(); con.close()

def save_electricity(user_id, units, emissions):
    con = connect_db()
    con.execute("""INSERT INTO electricity
        (user_id, units, emissions, record_date) VALUES (?, ?, ?, ?)""",
        (user_id, units, emissions, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    con.commit(); con.close()

def get_electricity_history(user_id):
    con = connect_db()
    rows = con.execute("""SELECT id, units, emissions, record_date
        FROM electricity WHERE user_id=? ORDER BY id DESC""", (user_id,)).fetchall()
    con.close(); return rows

def create_water_table():
    con = connect_db()
    con.execute("""CREATE TABLE IF NOT EXISTS water (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        litres REAL, record_date TEXT)""")
    con.commit(); con.close()

def save_water(user_id, litres):
    con = connect_db()
    con.execute("""INSERT INTO water (user_id, litres, record_date)
        VALUES (?, ?, ?)""",
        (user_id, litres, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    con.commit(); con.close()

def get_water_history(user_id):
    con = connect_db()
    rows = con.execute("""SELECT id, litres, record_date FROM water
        WHERE user_id=? ORDER BY id DESC""", (user_id,)).fetchall()
    con.close(); return rows

def create_waste_table():
    con = connect_db()
    con.execute("""CREATE TABLE IF NOT EXISTS waste (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        waste_type TEXT, quantity REAL, record_date TEXT)""")
    con.commit(); con.close()

def save_waste(user_id, waste_type, quantity):
    con = connect_db()
    con.execute("""INSERT INTO waste
        (user_id, waste_type, quantity, record_date) VALUES (?, ?, ?, ?)""",
        (user_id, waste_type, quantity, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    con.commit(); con.close()

def get_waste_history(user_id):
    con = connect_db()
    rows = con.execute("""SELECT id, waste_type, quantity, record_date FROM waste
        WHERE user_id=? ORDER BY id DESC""", (user_id,)).fetchall()
    con.close(); return rows

def create_users_table():
    con = connect_db()
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)""")
    con.commit(); con.close()

# Password security settings. PBKDF2 is built into Python's standard library.
PBKDF2_ITERATIONS = 600_000


def _hash_password(password):
    """Return a salted PBKDF2-SHA256 password hash for storage."""
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt),
        PBKDF2_ITERATIONS
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${password_hash}"


def _verify_password(password, stored_hash):
    """Verify PBKDF2 hashes and identify legacy SHA-256 hashes for upgrade."""
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            algorithm, iterations, salt, expected_hash = stored_hash.split("$", 3)
            if algorithm != "pbkdf2_sha256":
                return False, False
            calculated_hash = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt),
                int(iterations)
            ).hex()
            return hmac.compare_digest(calculated_hash, expected_hash), False
        except (ValueError, TypeError):
            return False, False

    # Older EcoTrack accounts used an unsalted SHA-256 hash.
    legacy_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    if hmac.compare_digest(legacy_hash, stored_hash):
        return True, True
    return False, False


def register_user(username, password):
    con = connect_db()
    try:
        hashed = _hash_password(password)
        con.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                    (username.strip(), hashed))
        con.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        con.close()


def login_user(username, password):
    con = connect_db()
    try:
        user = con.execute(
            "SELECT id, username, password FROM users WHERE username=?",
            (username.strip(),)
        ).fetchone()
        if user is None:
            return None

        valid, needs_upgrade = _verify_password(password, user[2])
        if not valid:
            return None

        # Upgrade old accounts automatically after a successful login.
        if needs_upgrade:
            upgraded_hash = _hash_password(password)
            con.execute("UPDATE users SET password=? WHERE id=?",
                        (upgraded_hash, user[0]))
            con.commit()
            user = (user[0], user[1], upgraded_hash)

        return user
    finally:
        con.close()

def add_user_id_to_transport():
    _add_user_column("transport")

def add_user_id_to_electricity():
    _add_user_column("electricity")

def add_user_id_to_water():
    _add_user_column("water")

def add_user_id_to_waste():
    _add_user_column("waste")
