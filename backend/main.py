from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from routers import auth, user, ticket, passenger, upload, profile

app = FastAPI(
    title="Ticket Booking API",
    description="A FastAPI application for ticket booking system with file upload and profile management capabilities",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(user.router)
app.include_router(ticket.router)
app.include_router(passenger.router)
app.include_router(upload.router)
app.include_router(profile.router)