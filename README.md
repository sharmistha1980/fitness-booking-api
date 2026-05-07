# Fitness Studio Booking API

## Project Overview
A robust, RESTful backend API for a fictional fitness studio. This application allows users to securely register, log in, view upcoming fitness classes, and book slots while preventing overbooking. It features JWT-based authentication, timezone management (IST), and data validation.

## Tech Stack
* **Language:** Python 3.12
* **Framework:** FastAPI
* **Database:** SQLite (Development)
* **ORM:** SQLAlchemy
* **Authentication:** JWT (JSON Web Tokens) with Passlib (Bcrypt)
* **Validation:** Pydantic V2
* **Testing:** Pytest

## Setup Instructions
Follow these steps to set up the project locally on a Windows machine.

1. **Clone the repository:**
   git clone <https://github.com/sharmistha1980/fitness-booking-api>
   cd fitness-booking-api

2. **Create a virtual environment:**
python -m venv venv

3. **Activate the virtual environment:**
venv\Scripts\activate

4. **Install dependencies:**
pip install -r requirements.txt

## How to Run Locally

1. **Start the FastAPI server:**
uvicorn main:app --reload

2. **Access the API:**

The server will run at http://127.0.0.1:8000

Open the interactive Swagger UI documentation at http://127.0.0.1:8000/docs to easily test all endpoints.

3. **Run Unit Tests (Optional):**
pytest -v

## API Usage
Here are sample cURL commands to test the API. (Note: Replace <YOUR_TOKEN> with the token received from the login endpoint).

1. **Sign Up**

curl -X 'POST' \
  '[http://127.0.0.1:8000/signup](http://127.0.0.1:8000/signup)' \
  -H 'Content-Type: application/json' \
  -d '{
  "name": "Shyam Kumar",
  "email": "shyam@example.com",
  "password": "password123"
}'

2. **Log In**

curl -X 'POST' \
  '[http://127.0.0.1:8000/login](http://127.0.0.1:8000/login)' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'username=shyam@example.com&password=password123'

3. **Create a Class (Requires Auth)**

curl -X 'POST' \
  '[http://127.0.0.1:8000/classes](http://127.0.0.1:8000/classes)' \
  -H 'Authorization: Bearer <YOUR_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
  "name": "Morning Yoga",
  "dateTime": "2025-06-15T10:00:00Z",
  "instructor": "Jane Smith",
  "availableSlots": 20
}'

4. **View Classes**

curl -X 'GET' '[http://127.0.0.1:8000/classes](http://127.0.0.1:8000/classes)'

5. **Book a Class (Requires Auth)**

curl -X 'POST' \
  '[http://127.0.0.1:8000/book](http://127.0.0.1:8000/book)' \
  -H 'Authorization: Bearer <YOUR_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
  "class_id": 1,
  "client_name": "Shyam Kumar",
  "client_email": "shyam@example.com"
}'

## Features

* **Secure Authentication:** JWT-based login with access and refresh tokens.
* **Smart Timezone Management:** Automatically converts and stores all class times in Indian Standard Time (IST).
* **Concurrency Control:** Built-in logic to deduct available slots and strictly prevent overbooking.
* **Data Validation:** Strict input validation using Pydantic (e.g., automatic email formatting checks).
* **Interactive Documentation:** Auto-generated Swagger UI and ReDoc for easy API testing.
* **Automated Testing:** Pre-configured Pytest suite with an isolated in-memory testing database.

## Screenshots
![Swagger UI screenshot 1](image.png)
![Swagger UI screenshot 2](image-1.png)

## Demo
https://github.com/user-attachments/assets/d99d79cd-9027-41b5-927a-d69f9144932a

## Usage/Examples

The easiest way to interact with and test the API is through the built-in Swagger UI. 

1. Start the server and navigate to `http://127.0.0.1:8000/docs`.
2. Expand the `POST /signup` route and execute it with your details.
3. Click the green **Authorize** padlock at the top right and enter your credentials.
4. You can now execute any protected route (like `POST /classes` or `POST /book`) directly from your browser without writing any extra code!

## Documentation

Because this API is built with FastAPI, comprehensive interactive documentation is automatically generated. Once the server is running, you can access:

* **Swagger UI (Interactive):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc (Static):** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## FAQ

#### Can I use a different database like PostgreSQL?
Yes! The app uses SQLAlchemy as an ORM. To switch to PostgreSQL, simply install `psycopg2` and update the `SQLALCHEMY_DATABASE_URL` in `database.py` to your Postgres connection string.

#### How are timezones handled?
The API expects standard UTC or naive datetimes in the JSON body. The backend uses the `pytz` library to intercept these times, convert them strictly to Indian Standard Time (IST), and store them cleanly in the database.

#### What happens if two users book the last slot at the exact same time?
The API checks the `availableSlots` integer before committing the booking to the database. If the slots drop to 0, it throws an HTTP 400 Bad Request error, effectively preventing overbooking.

## Skills

**Backend Development:** Python, RESTful API Design  
**Frameworks & Libraries:** FastAPI, SQLAlchemy, Pydantic, Passlib, Pytest  
**Database:** SQLite, Relational Database Design  
**Security:** JSON Web Tokens (JWT), Password Hashing (Bcrypt)

* [GitHub Profile](https://github.com/sharmistha1980)
* [LinkedIn Profile](www.linkedin.com/in/sharmistha-chatterjee-a90246258)
