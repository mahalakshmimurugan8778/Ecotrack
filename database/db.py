
from datetime import datetime, timezone
from supabase_client import supabase


# Keep these functions because app.py calls them at startup.
# Your tables have already been created in Supabase.

def create_table():
    pass

def create_electricity_table():
    pass

def create_water_table():
    pass

def create_waste_table():
    pass

def create_users_table():
    pass

def add_user_id_to_transport():
    pass

def add_user_id_to_electricity():
    pass

def add_user_id_to_water():
    pass

def add_user_id_to_waste():
    pass


def current_time():
    return datetime.now(timezone.utc).isoformat()


# TRANSPORT

def save_transport(user_id, vehicle, distance, emissions):
    supabase.table("transport").insert({
        "user_id": str(user_id),
        "vehicle": vehicle,
        "distance": distance,
        "emissions": emissions,
        "travel_date": current_time()
    }).execute()


def get_transport_history(user_id):
    response = (
        supabase.table("transport")
        .select("id, vehicle, distance, emissions, travel_date")
        .eq("user_id", str(user_id))
        .order("id", desc=True)
        .execute()
    )
    return [
        (r["id"], r["vehicle"], r["distance"],
         r["emissions"], r["travel_date"])
        for r in response.data
    ]


# ELECTRICITY

def save_electricity(user_id, units, emissions):
    supabase.table("electricity").insert({
        "user_id": str(user_id),
        "units": units,
        "emissions": emissions,
        "record_date": current_time()
    }).execute()


def get_electricity_history(user_id):
    response = (
        supabase.table("electricity")
        .select("id, units, emissions, record_date")
        .eq("user_id", str(user_id))
        .order("id", desc=True)
        .execute()
    )
    return [
        (r["id"], r["units"], r["emissions"], r["record_date"])
        for r in response.data
    ]


# WATER

def save_water(user_id, litres):
    supabase.table("water").insert({
        "user_id": str(user_id),
        "litres": litres,
        "record_date": current_time()
    }).execute()


def get_water_history(user_id):
    response = (
        supabase.table("water")
        .select("id, litres, record_date")
        .eq("user_id", str(user_id))
        .order("id", desc=True)
        .execute()
    )
    return [
        (r["id"], r["litres"], r["record_date"])
        for r in response.data
    ]


# WASTE

def save_waste(user_id, waste_type, quantity):
    supabase.table("waste").insert({
        "user_id": str(user_id),
        "waste_type": waste_type,
        "quantity": quantity,
        "record_date": current_time()
    }).execute()


def get_waste_history(user_id):
    response = (
        supabase.table("waste")
        .select("id, waste_type, quantity, record_date")
        .eq("user_id", str(user_id))
        .order("id", desc=True)
        .execute()
    )
    return [
        (r["id"], r["waste_type"], r["quantity"], r["record_date"])
        for r in response.data
    ]


# Authentication helpers (app.py currently uses Supabase Auth directly)

def register_user(username, password):
    return supabase.auth.sign_up({
        "email": username.strip(),
        "password": password
    })


def login_user(username, password):
    return supabase.auth.sign_in_with_password({
        "email": username.strip(),
        "password": password
    })
