import logging
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import pytz
from jose import JWTError, jwt

import models, schemas, auth
from database import engine, get_db

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create DB tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Fitness Studio Booking API",
    description="API for booking fitness classes with authentication and timezone management.",
    version="1.0.0"
)

IST = pytz.timezone('Asia/Kolkata')

# 1. POST /signup
@app.post("/signup", status_code=status.HTTP_201_CREATED, tags=["Authentication"], summary="Register a new user")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        logger.warning(f"Failed signup attempt: Email {user.email} already exists.")
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(name=user.name, email=user.email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    logger.info(f"New user registered: {user.email}")
    return {"message": "User created successfully"}

# 2. POST /login 
@app.post("/login", response_model=schemas.Token, tags=["Authentication"], summary="Log in to get access & refresh tokens")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == form_data.username).first()
    
    if not db_user or not auth.verify_password(form_data.password, db_user.hashed_password):
        logger.warning(f"Failed login attempt for email: {form_data.username}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    access_token = auth.create_access_token(data={"sub": db_user.email})
    refresh_token = auth.create_refresh_token(data={"sub": db_user.email})
    
    logger.info(f"User logged in successfully: {db_user.email}")
    return {
        "access_token": access_token, 
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

# 3. POST /refresh
@app.post("/refresh", response_model=dict, tags=["Authentication"], summary="Refresh an expired access token")
def refresh_access_token(token_data: schemas.TokenRefresh, db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token_data.refresh_token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        logger.warning("Attempted to refresh with an invalid or expired refresh token.")
        raise credentials_exception
    
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception
        
    new_access_token = auth.create_access_token(data={"sub": user.email})
    logger.info(f"Access token refreshed for user: {user.email}")
    
    return {"access_token": new_access_token, "token_type": "bearer"}

# 4. POST /classes (Requires Auth)
@app.post("/classes", response_model=schemas.ClassResponse, tags=["Classes"], summary="Create a new fitness class")
def create_class(
    fitness_class: schemas.ClassCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    dt = fitness_class.dateTime
    if dt.tzinfo is None:
        dt = pytz.utc.localize(dt).astimezone(IST)
    else:
        dt = dt.astimezone(IST)
    
    ist_naive = dt.replace(tzinfo=None)

    new_class = models.FitnessClass(
        name=fitness_class.name,
        dateTime=ist_naive,
        instructor=fitness_class.instructor,
        availableSlots=fitness_class.availableSlots
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    
    logger.info(f"Class '{new_class.name}' created by user {current_user.email}")
    return new_class

# 5. GET /classes
@app.get("/classes", response_model=List[schemas.ClassResponse], tags=["Classes"], summary="View all upcoming classes")
def get_classes(db: Session = Depends(get_db)):
    current_time_ist = datetime.now(IST).replace(tzinfo=None)
    classes = db.query(models.FitnessClass).filter(models.FitnessClass.dateTime > current_time_ist).all()
    return classes

# 6. POST /book (Requires Auth)
@app.post("/book", tags=["Bookings"], summary="Book a slot in a class")
def book_class(
    booking: schemas.BookingCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    fitness_class = db.query(models.FitnessClass).filter(models.FitnessClass.id == booking.class_id).first()
    if not fitness_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if fitness_class.availableSlots <= 0:
        logger.warning(f"User {current_user.email} attempted to book a full class (ID: {fitness_class.id})")
        raise HTTPException(status_code=400, detail="Class is fully booked")
    
    existing_booking = db.query(models.Booking).filter(
        models.Booking.class_id == booking.class_id, 
        models.Booking.user_id == current_user.id
    ).first()
    
    if existing_booking:
        raise HTTPException(status_code=400, detail="You have already booked this class")

    new_booking = models.Booking(
        user_id=current_user.id,
        class_id=booking.class_id,
        client_name=booking.client_name,
        client_email=booking.client_email
    )
    fitness_class.availableSlots -= 1

    db.add(new_booking)
    db.commit()
    
    logger.info(f"User {current_user.email} successfully booked class ID {booking.class_id}")
    return {"message": "Booking successful", "class_id": booking.class_id}

# 7. GET /bookings (Requires Auth)
@app.get("/bookings", response_model=List[schemas.BookingResponse], tags=["Bookings"], summary="View your bookings")
def get_bookings(
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    bookings = db.query(models.Booking).filter(models.Booking.user_id == current_user.id).all()
    return bookings