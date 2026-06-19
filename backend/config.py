import os
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

class Config:
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "0.0.0.0")
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/chatbot_db")
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-chatbot-key-codealpha")
    MODEL_PATH = os.getenv("MODEL_PATH", "model_data.json")
