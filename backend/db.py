import sys
from pymongo import MongoClient
from config import Config

_client = None

def get_db_client():
    """
    Initializes and returns a singleton MongoClient instance.
    """
    global _client
    if _client is None:
        try:
            # Connect to MongoDB with timeout settings to avoid hanging
            _client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
            # Trigger a connection test
            _client.admin.command('ping')
            print("Successfully connected to MongoDB Atlas/Instance.")
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}", file=sys.stderr)
            # Try to connect with a local fallback if Atlas failed and we didn't use localhost already
            if "localhost" not in Config.MONGO_URI and "127.0.0.1" not in Config.MONGO_URI:
                print("Attempting connection to local MongoDB fallback...", file=sys.stderr)
                try:
                    _client = MongoClient("mongodb://localhost:27017/chatbot_db", serverSelectionTimeoutMS=2000)
                    _client.admin.command('ping')
                    print("Connected to local fallback MongoDB.")
                except Exception as local_err:
                    print(f"Failed to connect to local fallback: {local_err}", file=sys.stderr)
                    # We still keep client instance to let errors propagate naturally during operations
                    _client = MongoClient(Config.MONGO_URI)
            else:
                _client = MongoClient(Config.MONGO_URI)
    return _client

def get_db():
    """
    Retrieves the database instance.
    """
    client = get_db_client()
    # Extract the database name from the connection string or default
    db_name = "chatbot_db"
    try:
        # Pymongo can extract dbname from URI if it's there
        if client.get_default_database() is not None:
            return client.get_default_database()
    except Exception:
        pass
    return client[db_name]

def get_intents_collection():
    return get_db()["intents"]

def get_chat_logs_collection():
    return get_db()["chat_logs"]

def get_sessions_collection():
    return get_db()["sessions"]

def close_db():
    global _client
    if _client is not None:
        _client.close()
        _client = None
        print("MongoDB connection closed.")
