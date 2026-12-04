from datetime import datetime, timedelta

import time
import hashlib

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from getpass import getpass
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

db_password = getpass("Database password: ")


# Connect to MariaDB
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="petcare_user",
        password=db_password,
        database="petcareconnect"
    )


# Homepage
@app.route("/")
def home():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Service")
    services = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("index.html", services=services)


# Client registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        address = request.form["address"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if not all([first_name, last_name, email, phone, password]):
            return render_template(
                "register.html",
                error="Please complete all required fields."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        password_hash = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor(buffered=True)

        try:

            cursor.execute(
                "SELECT ClientID FROM Client WHERE Email = %s OR Phone = %s",
                (email, phone)
            )

            if cursor.fetchone():
                return render_template(
                    "register.html",
                    error="An account with this email or phone already exists."
                )

            cursor.execute("""
                INSERT INTO Client
                (FirstName, LastName, Email, Phone, Address, PasswordHash)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                first_name,
                last_name,
                email,
                phone,
                address,
                password_hash
            ))

            conn.commit()

        except mysql.connector.Error as err:

            conn.rollback()
            app.logger.error("Registration failed: %s", err)

            return render_template(
                "register.html",
                error="Unable to create account."
            )

        finally:

            cursor.close()
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# Client login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        phone = request.form["phone"].strip()
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM Client WHERE Phone = %s",
            (phone,)
        )

        client = cursor.fetchone()

        cursor.close()
        conn.close()

        if client and check_password_hash(
            client["PasswordHash"], password
        ):

            session.clear()
            session["client_id"] = client["ClientID"]
            session["first_name"] = client["FirstName"]

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Incorrect phone number or password."
        )

    return render_template("login.html")


# Client dashboard
@app.route("/dashboard")
def dashboard():

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Pet WHERE ClientID = %s",
        (session["client_id"],)
    )

    pets = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("dashboard.html", pets=pets)


# Register a pet
@app.route("/register-pet", methods=["GET", "POST"])
def register_pet():

    if "client_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form["name"].strip()
        species = request.form["species"].strip()
        breed = request.form["breed"].strip()
        age = request.form["age"].strip()
        medical_needs = request.form["medical_needs"].strip()
        temperament = request.form["temperament"].strip()

        if not name or species not in [
            "Dog", "Cat", "Bird", "Rabbit", "Other"
        ]:
            return render_template(
                "register_pet.html",
                error="Please enter a valid pet name and species."
            )

        if age:
            try:
                age = int(age)

                if age < 0 or age > 100:
                    raise ValueError

            except ValueError:
                return render_template(
                    "register_pet.html",
                    error="Please enter a valid age."
                )
        else:
            age = None

        conn = get_db_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                INSERT INTO Pet
                (ClientID, Name, Species, Breed, Age,
                 MedicalNeeds, TemperamentNotes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                session["client_id"],
                name,
                species,
                breed,
                age,
                medical_needs,
                temperament
            ))

            conn.commit()

        except mysql.connector.Error as err:

            conn.rollback()
            app.logger.error("Pet registration failed: %s", err)

            return render_template(
                "register_pet.html",
                error="Unable to register pet."
            )

        finally:

            cursor.close()
            conn.close()

        return redirect(url_for("dashboard"))

    return render_template("register_pet.html")


# Logout
@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("home"))

# Temporary password reset tokens for local testing
reset_tokens = {}


# Forgot password
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form["email"].strip()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT ClientID FROM Client WHERE Email = %s",
            (email,)
        )

        client = cursor.fetchone()

        cursor.close()
        conn.close()

        if client:

            client_id = client["ClientID"]

            # Remove expired tokens and previous tokens
            for key, data in list(reset_tokens.items()):
                if (data["client_id"] == client_id
                        or data["expires"] < time.time()):
                    reset_tokens.pop(key, None)

            # Generate a secure random token
            token = secrets.token_urlsafe(32)

            token_hash = hashlib.sha256(
                token.encode()
            ).hexdigest()

            reset_tokens[token_hash] = {
                "client_id": client_id,
                "expires": time.time() + 900
            }

            # Local testing only
            reset_link = (
                "http://127.0.0.1:5000"
                + url_for("reset_password", token=token)
            )

            print("\nPASSWORD RESET LINK:")
            print(reset_link)
            print("Link expires in 15 minutes.\n")

        return render_template(
            "forgot_password.html",
            message="If the email is registered, "
                    "a password reset link has been generated."
        )

    return render_template("forgot_password.html")


# Reset password
@app.route("/reset-password/<token>",
           methods=["GET", "POST"])
def reset_password(token):

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    data = reset_tokens.get(token_hash)

    # Check whether the token is valid
    if not data or data["expires"] < time.time():

        reset_tokens.pop(token_hash, None)

        return render_template(
            "reset_password.html",
            error="This reset link is invalid or expired.",
            valid=False
        )

    if request.method == "POST":

        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if len(password) < 8:

            return render_template(
                "reset_password.html",
                error="Password must contain at least 8 characters.",
                valid=True
            )

        if password != confirm_password:

            return render_template(
                "reset_password.html",
                error="Passwords do not match.",
                valid=True
            )

        password_hash = generate_password_hash(password)

        # Consume the token so it cannot be reused
        if reset_tokens.pop(token_hash, None) is None:

            return render_template(
                "reset_password.html",
                error="This reset link has already been used.",
                valid=False
            )

        conn = get_db_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                UPDATE Client
                SET PasswordHash = %s
                WHERE ClientID = %s
            """, (
                password_hash,
                data["client_id"]
            ))

            conn.commit()

        except mysql.connector.Error:

            conn.rollback()

            return render_template(
                "reset_password.html",
                error="Unable to reset password. Request a new link.",
                valid=False
            )

        finally:

            cursor.close()
            conn.close()

        session.clear()

        return render_template(
            "reset_password.html",
            message="Password successfully updated! "
                    "You can now log in.",
            valid=False
        )

    return render_template(
        "reset_password.html",
        valid=True
    )

# Display all registered pets
@app.route("/my-pets")
def my_pets():

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM Pet
        WHERE ClientID = %s
        ORDER BY Name
    """, (session["client_id"],))

    pets = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "my_pets.html",
        pets=pets
    )
# Book a Service
@app.route("/book-service", methods=["GET", "POST"])
def book_service():

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT * FROM Pet WHERE ClientID = %s",
            (session["client_id"],)
        )
        pets = cursor.fetchall()

        cursor.execute("SELECT * FROM Service")
        services = cursor.fetchall()

        cursor.execute("""
            SELECT p.ProviderID, p.FirstName,
                   p.LastName, ps.ServiceID
            FROM Provider p
            JOIN ProviderService ps
            ON p.ProviderID = ps.ProviderID
        """)
        providers = cursor.fetchall()

        def show_form(error=None):
            return render_template(
                "booking.html",
                pets=pets,
                services=services,
                providers=providers,
                today=datetime.now().date().isoformat(),
                error=error
            )

        if request.method == "GET":
            return show_form()

        try:
            pet_id = int(request.form["pet_id"])
            service_id = int(request.form["service_id"])
            provider_id = int(request.form["provider_id"])

            start = datetime.fromisoformat(
                request.form["date"] + "T" +
                request.form["time"]
            )

        except (ValueError, KeyError):
            return show_form(
                "Please complete all fields correctly."
            )

        if start <= datetime.now():
            return show_form(
                "Please select a future appointment."
            )

        # Verify pet belongs to the client
        if not any(p["PetID"] == pet_id for p in pets):
            return show_form("Invalid pet selection.")

        # Verify service
        service = next(
            (s for s in services
             if s["ServiceID"] == service_id),
            None
        )

        if not service:
            return show_form("Invalid service selection.")

        # Calculate appointment end time
        end = start + timedelta(
            minutes=service["Duration"]
        )

        if end.date() != start.date():
            return show_form(
                "Appointment must end on the same day."
            )

        # Lock provider to prevent simultaneous bookings
        conn.commit()

        cursor.execute("""
            SELECT ProviderID
            FROM Provider
            WHERE ProviderID = %s
            FOR UPDATE
        """, (provider_id,))

        if not cursor.fetchone():
            conn.rollback()
            return show_form("Invalid provider.")

        # Check provider offers selected service
        cursor.execute("""
            SELECT ProviderID
            FROM ProviderService
            WHERE ProviderID = %s
            AND ServiceID = %s
        """, (provider_id, service_id))

        if not cursor.fetchone():
            conn.rollback()
            return show_form(
                "Provider does not offer this service."
            )

        # Check provider availability
        day = start.strftime("%A")

        cursor.execute("""
            SELECT AvailabilityID
            FROM Availability
            WHERE ProviderID = %s
            AND DayOfWeek = %s
            AND StartTime <= %s
            AND EndTime >= %s
        """, (
            provider_id,
            day,
            start.strftime("%H:%M:%S"),
            end.strftime("%H:%M:%S")
        ))

        if not cursor.fetchone():
            conn.rollback()
            return show_form(
                "Provider unavailable. "
                "Please choose another date or time."
            )

        # Prevent double-booking
        cursor.execute("""
            SELECT BookingID
            FROM Booking
            WHERE ProviderID = %s
            AND Status IN ('Pending', 'Confirmed')
            AND StartDateTime < %s
            AND EndDateTime > %s
            FOR UPDATE
        """, (
            provider_id,
            end,
            start
        ))

        if cursor.fetchone():
            conn.rollback()
            return show_form(
                "This appointment time is already booked."
            )

        # Insert appointment into database
        cursor.execute("""
            INSERT INTO Booking
            (ClientID, ProviderID, PetID, ServiceID,
             StartDateTime, EndDateTime,
             IsRecurring, Status)
            VALUES (%s, %s, %s, %s, %s, %s,
                    FALSE, 'Confirmed')
        """, (
            session["client_id"],
            provider_id,
            pet_id,
            service_id,
            start,
            end
        ))

        booking_id = cursor.lastrowid
        conn.commit()

        return redirect(
            url_for(
                "booking_confirmation",
                booking_id=booking_id
            )
        )

    except mysql.connector.Error as err:
        conn.rollback()
        app.logger.error("Booking failed: %s", err)

        return "Unable to process booking.", 500

    finally:
        cursor.close()
        conn.close()


# Booking Confirmation
@app.route("/booking-confirmation/<int:booking_id>")
def booking_confirmation(booking_id):

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.*,
               pet.Name AS PetName,
               s.ServiceName,
               s.BasePrice,
               CONCAT(p.FirstName, ' ', p.LastName)
               AS ProviderName
        FROM Booking b
        JOIN Pet pet ON b.PetID = pet.PetID
        JOIN Service s ON b.ServiceID = s.ServiceID
        JOIN Provider p ON b.ProviderID = p.ProviderID
        WHERE b.BookingID = %s
        AND b.ClientID = %s
    """, (
        booking_id,
        session["client_id"]
    ))

    booking = cursor.fetchone()

    cursor.close()
    conn.close()

    if not booking:
        return redirect(url_for("my_bookings"))

    return render_template(
        "booking_confirmation.html",
        booking=booking
    )


# My Bookings
@app.route("/my-bookings")
def my_bookings():

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.*,
               pet.Name AS PetName,
               s.ServiceName,
               s.BasePrice,
               CONCAT(p.FirstName, ' ', p.LastName)
               AS ProviderName
        FROM Booking b
        JOIN Pet pet ON b.PetID = pet.PetID
        JOIN Service s ON b.ServiceID = s.ServiceID
        JOIN Provider p ON b.ProviderID = p.ProviderID
        WHERE b.ClientID = %s
        ORDER BY b.StartDateTime DESC
    """, (session["client_id"],))

    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "my_bookings.html",
        bookings=bookings,
        now=datetime.now()
    )


# Cancel Booking
@app.route("/cancel-booking/<int:booking_id>",
           methods=["POST"])
def cancel_booking(booking_id):

    if "client_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE Booking
            SET Status = 'Cancelled'
            WHERE BookingID = %s
            AND ClientID = %s
            AND Status IN ('Pending', 'Confirmed')
            AND StartDateTime > NOW()
        """, (
            booking_id,
            session["client_id"]
        ))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        return "Unable to cancel appointment.", 500

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("my_bookings"))
# Run the website
if __name__ == "__main__":
    app.run(debug=False)