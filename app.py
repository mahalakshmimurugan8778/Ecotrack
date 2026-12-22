import streamlit as st
import pandas as pd
import plotly.express as px

from database.db import (
    create_table, save_transport, get_transport_history,
    create_electricity_table, save_electricity, get_electricity_history,
    create_water_table, save_water, get_water_history,
    create_waste_table, save_waste, get_waste_history,
    create_users_table, register_user, login_user,
    add_user_id_to_transport, add_user_id_to_electricity,
    add_user_id_to_water, add_user_id_to_waste,
)

st.set_page_config(page_title="EcoTrack", page_icon="🌱", layout="wide")
st.markdown("""
<style>
:root { --eco-dark:#14532d; --eco-green:#23834a; --eco-light:#eaf5ec; }
.stApp {background:linear-gradient(180deg,#f4faf5 0%,#f8fbf8 55%,#eef7ef 100%);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#e4f1e5 0%,#f1f8f1 100%);border-right:1px solid #d5e7d8;}
[data-testid="stSidebar"] h2 {letter-spacing:.3px;}
h1,h2,h3 {color:#1B5E35;font-weight:750;}
h1 {letter-spacing:-.7px;}
.stCaption {color:#587461;}
.stButton>button, [data-testid="stDownloadButton"] button {
 background:linear-gradient(100deg,#176b3a,#39965a);color:white;border:0;
 border-radius:11px;padding:10px 18px;font-weight:650;transition:all .2s ease;
 box-shadow:0 3px 10px rgba(23,107,58,.13);
}
.stButton>button:hover, [data-testid="stDownloadButton"] button:hover {
 background:linear-gradient(100deg,#10552e,#267a45);color:white;
 transform:translateY(-1px);border:0;
}
[data-testid="stMetric"] {
 background:rgba(255,255,255,.92);padding:19px 20px;border:1px solid #e0eee2;
 border-radius:16px;box-shadow:0 5px 18px rgba(24,75,42,.06);
}
[data-testid="stMetricLabel"] {color:#52705a;font-weight:600;}
[data-testid="stMetricValue"] {color:#174f2d;font-weight:750;}
[data-testid="stTabs"] button {font-weight:650;}
div[data-testid="stDataFrame"] {border:1px solid #e0eee2;border-radius:12px;overflow:hidden;}
hr {border-color:#dcebdd;}
.eco-hero {
 background:linear-gradient(115deg,#14532d 0%,#23834a 58%,#65ad78 100%);
 padding:28px 30px;border-radius:20px;color:white;margin:8px 0 25px;
 box-shadow:0 10px 26px rgba(20,83,45,.16);
}
.eco-hero h2 {color:white!important;margin:0 0 7px 0;font-size:1.8rem;}
.eco-hero p {color:#effaf1!important;margin:0;font-size:1rem;}
.eco-kicker {color:#d5f1dc;font-size:.78rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;}
.eco-note {background:#edf7ef;border-left:4px solid #39965a;padding:13px 16px;border-radius:8px;color:#28583a;}
</style>
""", unsafe_allow_html=True)

# Create tables, then safely add user_id to existing tables.
create_table()
create_electricity_table()
create_water_table()
create_waste_table()
create_users_table()
add_user_id_to_transport()
add_user_id_to_electricity()
add_user_id_to_water()
add_user_id_to_waste()

# Login and registration
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🌱 Welcome to EcoTrack")
    login_tab, register_tab = st.tabs(["Login", "Register"])
    with login_tab:
        st.subheader("Login to your account")

        username = st.text_input("Username", key="login_username")
        password = st.text_input(
            "Password", type="password", key="login_password"
        )

        if st.button("Login"):
            try:
                response = login_user(username.strip(), password)

                if response and response.user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = response.user.id
                    st.session_state.username = response.user.email
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

            except Exception as e:
                st.error(f"Login failed: {e}")
    with register_tab:
        st.subheader("Create a new account")
        new_username = st.text_input("Choose Username", key="register_username")
        new_password = st.text_input("Choose Password", type="password", key="register_password")
        confirm = st.text_input("Confirm Password", type="password", key="confirm_password")
        if st.button("Register"):
            if not new_username.strip() or not new_password:
                st.warning("Please fill all fields.")
            elif new_password != confirm:
                st.error("Passwords do not match.")
            else:
                if register_user(new_username, new_password):
                    st.success("Registration successful! Please login.")
                else:
                    st.error("Username already exists.")
    st.stop()

st.sidebar.markdown("<h2 style='color:#176B3A'>🌿 EcoTrack</h2><p style='color:#56745E'>Your Sustainability Companion</p><hr>", unsafe_allow_html=True)
st.sidebar.write(f"Welcome, {st.session_state.get('username', 'User')}!")
if st.sidebar.button("Logout"):
    for key in ("logged_in", "user_id", "username"):
        st.session_state.pop(key, None)
    st.rerun()

st.title("🌱 EcoTrack Dashboard")
st.write("Monitor your environmental impact every day.")
menu = st.sidebar.selectbox("Navigation", [
    "Dashboard", "Transport", "Transport History", "Electricity",
    "Electricity History", "Water", "Water History", "Waste",
    "Waste History", "Waste Analytics", "Analytics Dashboard"
])
uid = st.session_state.user_id

# Every dataset below is filtered to the signed-in user.
transport = get_transport_history(uid)
electricity = get_electricity_history(uid)
water = get_water_history(uid)
waste = get_waste_history(uid)
carbon = sum(float(r[3] or 0) for r in transport) + sum(float(r[2] or 0) for r in electricity)
water_total = sum(float(r[1] or 0) for r in water)
electricity_total = sum(float(r[1] or 0) for r in electricity)

if menu == "Dashboard":
    st.markdown("""<div class="eco-hero"><div class="eco-kicker">Your personal sustainability space</div><h2>🌱 Welcome to EcoTrack!</h2><p>Understand your footprint, build greener habits, and make every action count.</p></div>""", unsafe_allow_html=True)
    st.header("Your Environmental Overview")
    st.caption("A snapshot of the records you have added to EcoTrack.")
    c1,c2,c3 = st.columns(3)
    c1.metric("🌍 Carbon Footprint", f"{carbon:.2f} kg")
    c2.metric("💧 Water Consumption", f"{water_total:.2f} L")
    c3.metric("⚡ Energy Consumption", f"{electricity_total:.2f} kWh")
    st.divider()
    st.subheader("📈 Carbon Footprint Trend")
    if transport:
        df = pd.DataFrame(transport, columns=["ID","Vehicle","Distance","Emissions","Travel Date"]).sort_values("ID")
        st.line_chart(df.set_index("Travel Date")["Emissions"])
    else:
        st.info("No transport records available yet.")
    st.subheader("🌍 Daily Sustainability Tip")
    st.success("💧 Save water: Turn off the tap while brushing your teeth. Every drop counts!")
    st.markdown('<div class="eco-note">🌿 <b>Keep going!</b> Small actions today create a greener tomorrow.</div>', unsafe_allow_html=True)

elif menu == "Transport":
    st.header("🚗 Transport Carbon Calculator")
    vehicle = st.selectbox("Select your vehicle", ["Car","Bike","Bus","Train"])
    distance = st.number_input("Enter distance travelled (in km)", min_value=0.0, max_value=1000.0, value=0.0)
    factors = {"Car":0.192,"Bike":0.103,"Bus":0.089,"Train":0.041}
    if st.button("Calculate emissions"):
        emissions = distance * factors[vehicle]
        save_transport(uid, vehicle, distance, emissions)
        st.success("Calculation completed and saved!")
        st.metric("Estimated Carbon Emissions", f"{emissions:.3f} kg CO₂e")

elif menu == "Transport History":
    st.header("🚗 Transport History")
    if transport:
        df = pd.DataFrame(transport, columns=["ID","Vehicle","Distance","Emissions","Travel Date"])
        st.dataframe(df, use_container_width=True)
        st.metric("Total Transport Emissions", f"{df['Emissions'].sum():.2f} kg CO₂e")
    else: st.info("No transport records found.")

elif menu == "Electricity":
    st.header("⚡ Electricity Carbon Calculator")
    units = st.number_input("Enter electricity consumption (kWh)", min_value=0.0, max_value=10000.0, value=0.0)
    if st.button("Calculate Electricity Emissions"):
        emissions = units * 0.70
        save_electricity(uid, units, emissions)
        st.success("Electricity record saved successfully!")
        st.metric("Estimated Carbon Emissions", f"{emissions:.2f} kg CO₂e")
        st.metric("Electricity Consumption", f"{units:.2f} kWh")

elif menu == "Electricity History":
    st.header("📊 Electricity History")
    if electricity:
        df = pd.DataFrame(electricity, columns=["ID","Units (kWh)","Emissions (kg CO₂e)","Record Date"])
        st.dataframe(df, use_container_width=True)
        st.metric("Total Electricity Emissions", f"{df['Emissions (kg CO₂e)'].sum():.2f} kg CO₂e")
    else: st.info("No electricity records found.")

elif menu == "Water":
    st.header("💧 Water Consumption Tracker")
    litres = st.number_input("Enter water consumed (litres)", min_value=0.0, value=0.0)
    if st.button("Save Water"):
        save_water(uid, litres)
        st.success("Water record saved successfully!")

elif menu == "Water History":
    st.header("💧 Water Consumption History")
    if water:
        df = pd.DataFrame(water, columns=["ID","Water Consumption (Litres)","Record Date"])
        st.dataframe(df, use_container_width=True)
        st.metric("Total Water Consumption", f"{df['Water Consumption (Litres)'].sum():.2f} Litres")
    else: st.info("No water records found.")

elif menu == "Waste":
    st.header("♻️ Waste Management")
    st.write("Track your daily waste generation.")
    quantity = st.number_input("Enter waste generated (kg)", min_value=0.0, value=0.0)
    waste_type = st.selectbox("Select waste type", ["Plastic","Paper","Food","Metal","Other"])
    if st.button("Save Waste"):
        save_waste(uid, waste_type, quantity)
        st.success("Waste record saved successfully!")

elif menu == "Waste History":
    st.header("♻️ Waste History")
    if waste:
        df = pd.DataFrame(waste, columns=["ID","Waste Type","Quantity (kg)","Record Date"])
        st.dataframe(df, use_container_width=True)
        st.metric("Total Waste Generated", f"{df['Quantity (kg)'].sum():.2f} kg")
    else: st.info("No waste records found.")

elif menu == "Waste Analytics":
    st.header("📊 Waste Analytics")
    if waste:
        df = pd.DataFrame(waste, columns=["ID","Waste Type","Quantity (kg)","Record Date"])
        summary = df.groupby("Waste Type")["Quantity (kg)"].sum()
        st.plotly_chart(px.pie(values=summary.values, names=summary.index, title="Waste by Category", hole=0.4), use_container_width=True)
        st.plotly_chart(px.bar(x=summary.index, y=summary.values, labels={"x":"Waste Type","y":"Quantity (kg)"}, title="Waste Quantity by Category"), use_container_width=True)
    else: st.info("No waste records found.")

elif menu == "Analytics Dashboard":
    st.title("📊 EcoTrack Analytics Dashboard")
    st.caption("Explore your personal sustainability activity and download your reports.")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Transport Records", len(transport))
    c2.metric("Electricity Records", len(electricity))
    c3.metric("Water Records", len(water))
    c4.metric("Waste Records", len(waste))
    summary = pd.DataFrame({"Category":["Transport","Electricity","Water","Waste"],"Records":[len(transport),len(electricity),len(water),len(waste)]})
    st.subheader("📈 Environmental Data Summary")
    st.plotly_chart(px.bar(summary, x="Category", y="Records", color="Category", title="Records by Category"), use_container_width=True)

    st.subheader("📅 Monthly Environmental Trends")
    monthly_data = []
    for r in transport: monthly_data.append({"Date":r[4],"Category":"Transport"})
    for r in electricity: monthly_data.append({"Date":r[3],"Category":"Electricity"})
    for r in water: monthly_data.append({"Date":r[2],"Category":"Water"})
    for r in waste: monthly_data.append({"Date":r[3],"Category":"Waste"})
    if monthly_data:
        df = pd.DataFrame(monthly_data)
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        if not df.empty:
            df["Month"] = df["Date"].dt.to_period("M").astype(str)
            monthly = df.groupby(["Month","Category"]).size().reset_index(name="Records")
            fig = px.line(monthly, x="Month", y="Records", color="Category", markers=True, title="Monthly Environmental Trends")
            fig.update_xaxes(type="category", tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)
        else: st.info("No valid dates are available for the monthly chart.")
    else: st.info("No records available yet.")

    st.subheader("📥 Download Environmental Reports")
    left,right = st.columns(2)
    with left:
        if transport:
            df = pd.DataFrame(transport, columns=["ID","Vehicle","Distance","Emissions","Date"])
            st.download_button("🚗 Download Transport Report", df.to_csv(index=False), "transport_report.csv", "text/csv", use_container_width=True)
        if electricity:
            df = pd.DataFrame(electricity, columns=["ID","Units","Emissions","Date"])
            st.download_button("⚡ Download Electricity Report", df.to_csv(index=False), "electricity_report.csv", "text/csv", use_container_width=True)
    with right:
        if water:
            df = pd.DataFrame(water, columns=["ID","Litres","Date"])
            st.download_button("💧 Download Water Report", df.to_csv(index=False), "water_report.csv", "text/csv", use_container_width=True)
        if waste:
            df = pd.DataFrame(waste, columns=["ID","Waste Type","Quantity","Date"])
            st.download_button("♻️ Download Waste Report", df.to_csv(index=False), "waste_report.csv", "text/csv", use_container_width=True)
