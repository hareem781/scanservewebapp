# QR-Based Restaurant Ordering & Management System

A production-ready Web Application allowing customers to order food by scanning a QR code at their table, and providing a real-time management dashboard for the restaurant staff.

## Features

- **Guest Interface:** Access menu and place orders anonymously by scanning a table-specific QR Code. Includes dynamic mobile-first UI with glassmorphism aesthetics.
- **Restaurant Dashboard:** Real-time incoming order updates using Django Channels (WebSockets). Staff can manage order statuses and receive 'Call Waiter' notifications aloud.
- **Global Admin Panel:** Manage multiple restaurants and view global analytics.

## Tech Stack

- **Backend:** Python (Django 5, Django REST Framework, Django Channels, Daphne ASGI server)
- **Frontend:** HTML, CSS, JavaScript (Mobile-first, Premium Custom UI)
- **Database:** SQLite (default for development)

## Setup & Running Locally

Follow these instructions to run the application on your machine.

1. **Navigate to the Project Root:**
   ```bash
   cd qr_ordering_project
   ```

2. **Activate the Virtual Environment (Windows):**
   ```bash
   ..\venv\Scripts\activate
   ```
   *(Assuming the environment `venv` is outside the innermost project folder)*

3. **Install Dependencies (if not already installed):**
   ```bash
   pip install django channels daphne pillow qrcode djangorestframework
   ```

4. **Database & Setup Migrations:**
   ```bash
   python manage.py makemigrations core
   python manage.py migrate
   ```

5. **Generate Sample Data (Optional but recommended):**
   ```bash
   python manage.py sample_data
   ```
   *This command creates an Admin user (admin/admin), a sample restaurant "The Great Indian Kitchen", 5 tables, and various food items.*

6. **Run the ASGI Web Server:**
   You must run the app using Daphne (ASGI) to support WebSockets.
   ```bash
   daphne -p 8000 qr_ordering_project.asgi:application
   ```

## Testing the Flow

1. **Restaurant Dashboard:** Go to `http://127.0.0.1:8000/restaurant/`. Log in with username `admin` and password `admin` (if sample data used). Keep this tab open.
2. **Customer UI:** Open a new tab and go to `http://127.0.0.1:8000/c/1/1/` to simulate scanning the QR code for Table 1 at Restaurant ID 1.
3. Browse the menu adding items to the cart, invoke 'Call Waiter', and place the order.
4. Watch the Restaurant Dashboard update in real-time with an audible ding and on-screen toast!
