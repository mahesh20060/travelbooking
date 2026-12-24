import os
import uuid
from datetime import datetime
from functools import wraps

import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash





# ---------------- AWS CONNECTION ----------------
REGION = os.environ.get("AWS_REGION", "eu-north-1")

dynamodb = boto3.resource('dynamodb', region_name=REGION)
sns = boto3.client('sns', region_name=REGION)

users_table = dynamodb.Table('Traveluserid')
data_table = dynamodb.Table('travelhistory')

SNS_TOPIC_ARN = "arn:aws:sns:eu-north-1:095198404460:travelbooking:6bdbc7fe-a176-44a2-be46-00feaaa5e681 sed -i 's/6bdbc7fe-a176-44a2-be46-00feaaa5e681$/6bdbc7fe-a176-44a2-be46-00feaaa5e681"/' app.py
python3 app.py
"

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "travelbooking-dev-secret-key-change-in-prod")

# ==============================================================================
# AWS Configuration (Uses IAM Role on EC2, or environment variables locally)
# ==============================================================================
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
USERS_TABLE_NAME = os.environ.get("DYNAMODB_USERS_TABLE", "TravelBooking_Users")
BOOKINGS_TABLE_NAME = os.environ.get("DYNAMODB_BOOKINGS_TABLE", "TravelBooking_Bookings")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")

# Initialize Boto3 clients/resources
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
sns_client = boto3.client("sns", region_name=AWS_REGION)

users_table = dynamodb.Table(USERS_TABLE_NAME)
bookings_table = dynamodb.Table(BOOKINGS_TABLE_NAME)

# ==============================================================================
# Sample Travel Inventory (Buses, Trains, Flights, Hotels)
# ==============================================================================
TRAVEL_INVENTORY = {
    "bus": [
        {
            "id": "BUS-101",
            "operator": "SkyLine Express",
            "route": "New York -> Boston",
            "departure": "08:00 AM",
            "arrival": "12:30 PM",
            "price": 45,
            "type": "AC Sleeper",
        },
        {
            "id": "BUS-102",
            "operator": "MetroCoach",
            "route": "New York -> Washington DC",
            "departure": "10:15 AM",
            "arrival": "02:45 PM",
            "price": 38,
            "type": "Standard Seater",
        },
        {
            "id": "BUS-103",
            "operator": "GreenMile Travels",
            "route": "Chicago -> Detroit",
            "departure": "01:00 PM",
            "arrival": "06:15 PM",
            "price": 52,
            "type": "Luxury Recliner",
        },
    ],
    "train": [
        {
            "id": "TRN-201",
            "operator": "Amtrak Acela",
            "route": "New York -> Philadelphia",
            "departure": "07:30 AM",
            "arrival": "08:50 AM",
            "price": 85,
            "type": "Business Class",
        },
        {
            "id": "TRN-202",
            "operator": "Northeast Regional",
            "route": "Boston -> New York",
            "departure": "11:00 AM",
            "arrival": "03:15 PM",
            "price": 65,
            "type": "Coach",
        },
        {
            "id": "TRN-203",
            "operator": "Pacific Surfliner",
            "route": "Los Angeles -> San Diego",
            "departure": "02:30 PM",
            "arrival": "05:20 PM",
            "price": 42,
            "type": "Standard",
        },
    ],
    "flight": [
        {
            "id": "FLT-301",
            "operator": "Delta Air Lines",
            "route": "JFK -> LAX",
            "departure": "09:00 AM",
            "arrival": "12:15 PM",
            "price": 320,
            "type": "Economy",
        },
        {
            "id": "FLT-302",
            "operator": "United Airlines",
            "route": "ORD -> SFO",
            "departure": "01:45 PM",
            "arrival": "04:10 PM",
            "price": 280,
            "type": "Economy Plus",
        },
        {
            "id": "FLT-303",
            "operator": "JetBlue Airways",
            "route": "BOS -> MIA",
            "departure": "06:20 PM",
            "arrival": "09:45 PM",
            "price": 210,
            "type": "Mint / Economy",
        },
    ],
    "hotel": [
        {
            "id": "HTL-401",
            "name": "The Grand Horizon",
            "location": "Manhattan, New York",
            "category": "luxury",
            "rating": "4.9",
            "price": 350,
            "amenities": "Spa, Rooftop Pool, Free Breakfast",
        },
        {
            "id": "HTL-402",
            "name": "CozyStay Inn",
            "location": "Downtown, Chicago",
            "category": "budget",
            "rating": "4.2",
            "price": 89,
            "amenities": "Free Wi-Fi, 24/7 Front Desk",
        },
        {
            "id": "HTL-403",
            "name": "Oceanic Palace Resort",
            "location": "Miami Beach, FL",
            "category": "luxury",
            "rating": "4.8",
            "price": 420,
            "amenities": "Private Beach, Concierge, Fine Dining",
        },
        {
            "id": "HTL-404",
            "name": "UrbanRest Hostel & Suites",
            "location": "Austin, TX",
            "category": "budget",
            "rating": "4.3",
            "price": 65,
            "amenities": "Free Wi-Fi, Shared Lounge, Coffee",
        },
    ],
}


# ==============================================================================
# Helper Functions
# ==============================================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_email" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


def send_sns_notification(subject, message):
    """Send real-time email notification via Amazon SNS."""
    if not SNS_TOPIC_ARN:
        app.logger.info("SNS_TOPIC_ARN not set. Skipping SNS notification: %s", subject)
        return False
    try:
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=subject[:100],  # SNS subject max length is 100 chars
            Message=message,
        )
        return True
    except (ClientError, NoCredentialsError) as e:
        app.logger.error("Failed to send SNS notification: %s", e)
        return False


# ==============================================================================
# Routes
# ==============================================================================
@app.route("/")
def index():
    return render_template(
        "index.html",
        inventory=TRAVEL_INVENTORY,
        user_name=session.get("user_name"),
        user_email=session.get("user_email"),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        action = request.form.get("action")
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email and password are required.", "danger")
            return redirect(url_for("login"))

        if action == "register":
            full_name = request.form.get("full_name", "").strip()
            if not full_name:
                flash("Full name is required for registration.", "danger")
                return redirect(url_for("login"))

            try:
                # Check if user already exists in DynamoDB
                resp = users_table.get_item(Key={"email": email})
                if "Item" in resp:
                    flash("An account with this email already exists. Please log in.", "warning")
                    return redirect(url_for("login"))

                users_table.put_item(
                    Item={
                        "email": email,
                        "full_name": full_name,
                        "password_hash": generate_password_hash(password),
                        "created_at": datetime.utcnow().isoformat(),
                    }
                )
                session["user_email"] = email
                session["user_name"] = full_name
                flash("Registration successful! Welcome to TravelBooking.", "success")
                return redirect(url_for("index"))
            except (ClientError, NoCredentialsError) as e:
                flash(f"AWS DynamoDB Error: {str(e)}", "danger")
                return redirect(url_for("login"))

        elif action == "login":
            try:
                resp = users_table.get_item(Key={"email": email})
                user = resp.get("Item")
                if not user or not check_password_hash(user["password_hash"], password):
                    flash("Invalid email or password.", "danger")
                    return redirect(url_for("login"))

                session["user_email"] = user["email"]
                session["user_name"] = user["full_name"]
                flash(f"Welcome back, {user['full_name']}!", "success")
                return redirect(url_for("index"))
            except (ClientError, NoCredentialsError) as e:
                flash(f"AWS DynamoDB Error: {str(e)}", "danger")
                return redirect(url_for("login"))

    return render_template("login.html", user_email=session.get("user_email"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/api/book", methods=["POST"])
@login_required
def create_booking():
    data = request.get_json() or {}
    travel_type = data.get("travel_type")
    item_id = data.get("item_id")
    travel_date = data.get("travel_date")
    seat_number = data.get("seat_number", "N/A")
    guests = int(data.get("guests", 1))

    if not travel_type or not item_id or not travel_date:
        return jsonify({"error": "Missing required booking details."}), 400

    # Find item in inventory
    items = TRAVEL_INVENTORY.get(travel_type, [])
    selected_item = next((i for i in items if i["id"] == item_id), None)
    if not selected_item:
        return jsonify({"error": "Selected travel option not found."}), 404

    booking_id = f"TB-{uuid.uuid4().hex[:8].upper()}"
    total_price = selected_item["price"] * guests
    user_email = session["user_email"]
    user_name = session.get("user_name", "Traveler")

    booking_record = {
        "booking_id": booking_id,
        "user_email": user_email,
        "user_name": user_name,
        "travel_type": travel_type,
        "item_id": item_id,
        "title": selected_item.get("operator") or selected_item.get("name"),
        "details": selected_item.get("route") or selected_item.get("location"),
        "travel_date": travel_date,
        "seat_number": seat_number,
        "guests": guests,
        "total_price": total_price,
        "status": "CONFIRMED",
        "created_at": datetime.utcnow().isoformat(),
    }

    try:
        bookings_table.put_item(Item=booking_record)
    except (ClientError, NoCredentialsError) as e:
        return jsonify({"error": f"Failed to save booking to DynamoDB: {str(e)}"}), 500

    # Send SNS Confirmation Email
    sns_subject = f"TravelBooking Confirmed: {booking_id}"
    sns_message = (
        f"Hello {user_name},\n\n"
        f"Your {travel_type.upper()} booking has been CONFIRMED!\n\n"
        f"Booking ID: {booking_id}\n"
        f"Provider: {booking_record['title']}\n"
        f"Route/Location: {booking_record['details']}\n"
        f"Travel Date: {travel_date}\n"
        f"Seat: {seat_number}\n"
        f"Guests/Tickets: {guests}\n"
        f"Total Paid: ${total_price}\n\n"
        f"Thank you for choosing TravelBooking!"
    )
    send_sns_notification(sns_subject, sns_message)

    return jsonify({"message": "Booking confirmed!", "booking": booking_record}), 201


@app.route("/bookings")
@login_required
def view_bookings():
    user_email = session["user_email"]
    user_bookings = []
    try:
        # Scan with filter for user_email (beginner-friendly; GSI recommended for scale)
        response = bookings_table.scan(
            FilterExpression="user_email = :email",
            ExpressionAttributeValues={":email": user_email},
        )
        user_bookings = response.get("Items", [])
        user_bookings.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    except (ClientError, NoCredentialsError) as e:
        flash(f"Could not fetch bookings from DynamoDB: {str(e)}", "danger")

    return render_template(
        "bookings.html",
        bookings=user_bookings,
        user_name=session.get("user_name"),
        user_email=user_email,
    )


@app.route("/api/cancel/<booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    user_email = session["user_email"]
    user_name = session.get("user_name", "Traveler")

    try:
        resp = bookings_table.get_item(Key={"booking_id": booking_id})
        booking = resp.get("Item")
        if not booking or booking.get("user_email") != user_email:
            return jsonify({"error": "Booking not found."}), 404

        if booking.get("status") == "CANCELLED":
            return jsonify({"error": "Booking is already cancelled."}), 400

        bookings_table.update_item(
            Key={"booking_id": booking_id},
            UpdateExpression="SET #s = :status, cancelled_at = :cat",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":status": "CANCELLED",
                ":cat": datetime.utcnow().isoformat(),
            },
        )

        # Send SNS Cancellation Email
        sns_subject = f"TravelBooking Cancelled: {booking_id}"
        sns_message = (
            f"Hello {user_name},\n\n"
            f"Your booking ({booking_id}) for {booking.get('title')} "
            f"({booking.get('details')}) on {booking.get('travel_date')} has been CANCELLED.\n\n"
            f"If you did not request this cancellation, please contact support."
        )
        send_sns_notification(sns_subject, sns_message)

        return jsonify({"message": "Booking cancelled successfully."}), 200
    except (ClientError, NoCredentialsError) as e:
        return jsonify({"error": f"AWS Error: {str(e)}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
