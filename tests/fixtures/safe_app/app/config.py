import os

API_KEY = os.environ.get("API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DEBUG = os.environ.get("FLASK_DEBUG") == "1"
