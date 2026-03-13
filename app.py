import streamlit as st
import pandas as pd
from core_logic import *
from db import *

# ---------- UI ENHANCEMENT ----------
def style_app():
    st.markdown("""
        <style>
        /* Main background and font */
        .stApp {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #1e3a8a !important;
            color: white;
        }
        [data-testid="stSidebar"] * {
            color: white !important;
        }

        /* Buttons */
        .stButton>button {
            width: 100%;
            border-radius: 20px;
            border: none;
            background-color: #2563eb;
            color: white;
            font-weight: bold;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .stButton>button:hover {
            background-color: #1d4ed8;
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        }

        /* Input fields */
        .stTextInput>div>div>input, .stNumberInput>div>div>input {
            border-radius: 10px;
        }

        /* Cards/Containers for better separation */
        div.stBlock {
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
        }
        
        /* Headers */
        h1 {
            color: #1e3a8a;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }
        </style>
    """, unsafe_allow_html=True)

st.set_page_config("Airline Booking System", layout="wide", page_icon="✈️")
style_app() # Applying the styles
st.title("✈️ Airline Booking System")

# ---------- SESSION ----------
if "role" not in st.session_state:
    st.session_state.role = None
    st.session_state.username = None

def logout():
    st.session_state.role = None
    st.session_state.username = None

# ---------- ENTRY ----------
if st.session_state.role is None:
    # Adding a decorative image/header for the login page
    st.markdown("### Welcome to the Skyways Portal")
    t1, t2, t3 = st.tabs(["Admin Login", "User Login", "Register"])

    # ADMIN LOGIN
    with t1:
        u = st.text_input("Admin Username", key="adm_u")
        p = st.text_input("Password", type="password", key="adm_p")
        if st.button("Admin Login"):
            if authenticate_user(u, p, "admin"):
                st.session_state.role = "admin"
                st.session_state.username = u
                st.rerun() # Refresh to show dashboard
            else:
                st.error("Invalid admin credentials")

    # USER LOGIN
    with t2:
        u = st.text_input("Username", key="usr_u")
        p = st.text_input("Password", type="password", key="usr_p")
        if st.button("User Login"):
            if authenticate_user(u, p, "user"):
                st.session_state.role = "user"
                st.session_state.username = u
                st.rerun()
            else:
                st.error("Invalid user credentials")

    # REGISTER
    with t3:
        u = st.text_input("New Username", key="reg_u")
        p = st.text_input("New Password", type="password", key="reg_p")
        if st.button("Register"):
            if authenticate_user(u, p, "user") or authenticate_user(u, p, "admin"):
                st.error("Username already exists")
            else:
                register_user(u, p)
                st.success("Registered successfully. Please login.")

    st.stop()

# ---------- LOAD DATA ----------
flights = load_flights_from_db()
passengers = load_passengers_from_db()

st.sidebar.button("Logout", on_click=logout)

# ---------- ADMIN ----------
if st.session_state.role == "admin":
    st.subheader("🛠️ Admin Dashboard")

    admin_menu = st.sidebar.radio(
        "Admin Menu",
        ["Manage Airlines", "View Passengers"],
        key="admin_menu"
    )

    # MANAGE AIRLINES
    if admin_menu == "Manage Airlines":
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown("#### Add/Update Flight")
            airline = st.text_input("Airline").upper()
            cls = st.text_input("Class").upper()
            seats = st.number_input("Seats", min_value=0)

            if st.button("Save Airline"):
                save_flight_to_db(airline, cls, seats)
                flights = load_flights_from_db()
                st.success("Airline details saved")

        with col2:
            st.markdown("#### Current Inventory")
            rows = [[a, c, s] for a, cs in flights.items() for c, s in cs.items()]
            st.table(pd.DataFrame(rows, columns=["Airline", "Class", "Seats"]))

    # VIEW PASSENGERS
    elif admin_menu == "View Passengers":
        if not passengers:
            st.info("No passengers booked yet.")
        else:
            df = pd.DataFrame(
                passengers,
                columns=[
                    "Ticket Number", "Username", "Passenger Name",
                    "Age", "Gender", "Airline", "Class",
                    "From City", "To City"
                ]
            )
            st.dataframe(df, use_container_width=True)

# ---------- USER ----------
else:
    st.subheader(f"👋 Welcome back, {st.session_state.username}!")

    menu = st.sidebar.radio(
        "Menu",
        ["Flight Availability", "Book Ticket", "Cancel Ticket", "Modify My Details"],
        key="user_menu"
    )

    # FLIGHT AVAILABILITY
    if menu == "Flight Availability":
        st.markdown("#### Available Flights")
        rows = [[a, c, s] for a, cs in flights.items() for c, s in cs.items()]
        st.table(pd.DataFrame(rows, columns=["Airline", "Class", "Seats"]))

    # BOOK TICKET
    elif menu == "Book Ticket":
        st.markdown("#### Passenger Information")
        c1, c2 = st.columns(2)
        with c1:
            airline = st.selectbox("Airline", list(flights.keys()))
            cls = st.selectbox("Class", list(flights[airline].keys()))
            name = st.text_input("Passenger Name")
            age = st.number_input("Age", min_value=1)
        with c2:
            gender = st.selectbox("Gender", ["M", "F", "O"])
            fc = st.text_input("From City")
            tc = st.text_input("To City")

        if st.button("Confirm Booking"):
            ok, p = book_ticket_logic(
                flights, passengers,
                airline, cls, name.upper(),
                age, gender, fc.upper(), tc.upper()
            )
            if ok:
                save_passenger_to_db([
                    p[0], st.session_state.username,
                    p[1], p[2], p[3],
                    p[4], p[5], p[6], p[7]
                ])
                save_flight_to_db(airline, cls, flights[airline][cls])

                flights = load_flights_from_db()
                passengers = load_passengers_from_db()

                st.success(f"Ticket booked successfully! Ticket ID: {p[0]}")
                st.balloons()
            else:
                st.error(p)

    # CANCEL TICKET
    elif menu == "Cancel Ticket":
        ticket = st.text_input("Enter Ticket Number to Cancel")
        if st.button("Cancel My Ticket"):
            ok, p = cancel_ticket_logic(flights, passengers, ticket)
            if ok and p and p[1] == st.session_state.username:
                delete_passenger_from_db(ticket)
                save_flight_to_db(p[5], p[6], flights[p[5]][p[6]])

                flights = load_flights_from_db()
                passengers = load_passengers_from_db()

                st.success("Ticket cancelled successfully")
            else:
                st.error("Invalid ticket number or you do not own this ticket")

    # MODIFY DETAILS
    elif menu == "Modify My Details":
        my = [p for p in passengers if p[1] == st.session_state.username]

        if not my:
            st.info("You have not booked any tickets yet.")
        else:
            ticket = st.selectbox("Select Ticket to Modify", [p[0] for p in my])
            p = next(x for x in my if x[0] == ticket)

            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Passenger Name", p[2])
                age = st.number_input("Age", value=p[3], min_value=1)
                gender = st.selectbox(
                    "Gender",
                    ["M", "F", "O"],
                    index=["M", "F", "O"].index(p[4].upper())
                )
            with col2:
                fc = st.text_input("From City", p[7])
                tc = st.text_input("To City", p[8])

            if st.button("Update Details"):
                update_passenger_details(
                    ticket,
                    name.upper(),
                    age,
                    gender,
                    fc.upper(),
                    tc.upper()
                )

                passengers = load_passengers_from_db()
                st.success("Passenger details updated successfully")