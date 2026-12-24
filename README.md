# TravelBooking — Cloud-Based Travel Booking Platform

TravelBooking is a full-stack, cloud-based travel booking platform built with **Python Flask**, **HTML/CSS/JavaScript**, and **AWS Services** (**Amazon EC2**, **Amazon DynamoDB**, **Amazon SNS**, and **AWS IAM**). Users can register, log in, search for buses, trains, flights, and hotels, pick bus seats, filter hotels by luxury or budget, view booking summaries, and cancel bookings with real-time email notifications.

---

## 1. Folder Structure

```text
travelbooking/
├── app.py                  # Flask backend + Boto3 AWS integration
├── requirements.txt        # Python dependencies (Flask, Boto3, Werkzeug)
├── README.md               # Complete project & AWS setup documentation
└── templates/              # All HTML, inline CSS, and inline JS files
    ├── index.html          # Search, filter, bus seat picker, and booking modal
    ├── login.html          # User login and registration
    └── bookings.html       # Booking summary, history, and cancellation
```

---

## 2. DynamoDB Database Design

TravelBooking uses two Amazon DynamoDB tables:

| Table Name | Partition Key (Type) | Purpose |
| :--- | :--- | :--- |
| `TravelBooking_Users` | `email` (String) | Stores registered user profiles (`full_name`, `password_hash`, `created_at`). |
| `TravelBooking_Bookings` | `booking_id` (String) | Stores all reservations & history (`user_email`, `travel_type`, `item_id`, `title`, `details`, `travel_date`, `seat_number`, `guests`, `total_price`, `status`, `created_at`). |

### How to Create the Tables Manually in AWS Console
1. Sign in to the **AWS Management Console** and open **DynamoDB**.
2. Click **Create table**.
3. **Table 1 (`TravelBooking_Users`)**:
   - **Table name**: `TravelBooking_Users`
   - **Partition key**: `email` (Type: `String`)
   - Leave default settings (On-demand or Provisioned) and click **Create table**.
4. **Table 2 (`TravelBooking_Bookings`)**:
   - **Table name**: `TravelBooking_Bookings`
   - **Partition key**: `booking_id` (Type: `String`)
   - Leave default settings and click **Create table**.

---

## 3. Amazon SNS Setup (Real-Time Emails)

1. Open **Amazon SNS** in the AWS Console.
2. Go to **Topics** → **Create topic**.
   - **Type**: `Standard`
   - **Name**: `TravelBookingNotifications`
   - Click **Create topic** and copy the **Topic ARN** (e.g., `arn:aws:sns:us-east-1:123456789012:TravelBookingNotifications`).
3. Inside the topic, click **Create subscription**:
   - **Protocol**: `Email`
   - **Endpoint**: Enter your email address.
4. Check your inbox and click **Confirm subscription** in the AWS confirmation email.

---

## 4. AWS IAM Role Setup (For EC2)

1. Open **IAM** in the AWS Console → **Roles** → **Create role**.
2. **Trusted entity type**: `AWS service` → **Use case**: `EC2` → **Next**.
3. Attach the following policies (or create a least-privilege custom policy):
   - `AmazonDynamoDBFullAccess` (or scoped to `TravelBooking_Users` and `TravelBooking_Bookings`)
   - `AmazonSNSFullAccess` (or scoped to `sns:Publish` on your topic ARN)
4. **Role name**: `TravelBookingEC2Role` → **Create role**.

---

## 5. Amazon EC2 Deployment

1. Launch an **Amazon Linux 2023** or **Ubuntu** EC2 instance (`t2.micro` / `t3.micro`).
2. Under **Advanced details → IAM instance profile**, select `TravelBookingEC2Role`.
3. Configure the **Security Group** to allow inbound traffic on:
   - Port `22` (SSH)
   - Port `5000` (Flask app) or Port `80` (HTTP)
4. SSH into your EC2 instance and run:
   ```bash
   sudo yum update -y
   sudo yum install -y python3 python3-pip git
   # Upload or clone your travelbooking/ folder, then:
   cd travelbooking
   pip3 install -r requirements.txt

   export AWS_REGION="us-east-1"
   export SNS_TOPIC_ARN="arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:TravelBookingNotifications"
   export FLASK_SECRET_KEY="your-secure-random-key"

   python3 app.py
   ```
5. Open `http://<EC2-PUBLIC-IP>:5000` in your browser.

---

## 6. Testing the Full Booking Flow

1. **Register / Login**: Click **Login / Register**, create an account, and verify the user item appears in `TravelBooking_Users`.
2. **Search & Book**:
   - Switch between **Buses**, **Trains**, **Flights**, and **Hotels**.
   - For **Buses**, click **Book Now** and pick a seat (e.g., `A1`) in the seat picker.
   - For **Hotels**, use the dropdown to filter by **Luxury** or **Budget**.
3. **Verify DynamoDB & SNS**:
   - Confirm the booking appears in **My Bookings** and in the `TravelBooking_Bookings` DynamoDB table.
   - Check your email for the **Booking Confirmed** SNS notification.
4. **Cancel Booking**:
   - Go to **My Bookings**, click **Cancel Booking**, and verify the status updates to `CANCELLED` and a **Booking Cancelled** email arrives via SNS.
