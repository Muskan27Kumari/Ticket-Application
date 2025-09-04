from pymongo import MongoClient
from config import settings
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get MongoDB connection string from environment or use default
DATABASE_URL = os.getenv("DATABASE_URL", settings.DATABASE_URL)
logger.info(f"Connecting to MongoDB at: {DATABASE_URL}")

try:
    # Create MongoDB client
    client = MongoClient(DATABASE_URL, serverSelectionTimeoutMS=5000)
    
    # Test the connection
    client.admin.command('ping')
    logger.info("Successfully connected to MongoDB")
    
    # Get database
    db = client.get_database()
    
    # Collections
    users = db.users
    tickets = db.tickets
    passengers = db.passengers
    profiles = db.profiles
    
    logger.info("Database collections initialized successfully")
    
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    raise
