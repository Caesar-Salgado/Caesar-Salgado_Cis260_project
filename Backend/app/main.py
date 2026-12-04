
from flask import Flask
from flask_cors import CORS

from app.config import settings

# creating settings

def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        MONGO_URI = settings.MONGO_URI,
        MONGO_DB = settings.MONGO_DB,
        REDIS_URL = settings.REDIS_URL,
        SECRET_KEY = settings.SECRET_KEY,
        DEBUG = settings.DEBUG,
    )

    CORS(app, origins = settings.CORS_ORIGINS)

    #init_extensions(app)

    #register_error_handlers(app)


    return app 