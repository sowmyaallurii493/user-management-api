import os
from dotenv import load_dotenv

# This loads values from .env file into environment variables
load_dotenv()

# Now we read those values and store them in Python variables
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
