import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from .extensions import db


def create_app():
    app = Flask(__name__)
    database_url = os.getenv('DATABASE_URL', 'sqlite:///showroom360_dev.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql+psycopg://', 1)
    elif database_url.startswith('postgresql://'):
        database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JWT_SECRET_KEY=os.getenv('JWT_SECRET_KEY', 'dev-only-change-me'),
        JSON_SORT_KEYS=False,
    )
    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)
    CORS(app, resources={r'/api/*': {'origins': os.getenv('CORS_ORIGINS', '*').split(',')}})

    from . import models
    from .routes import api
    app.register_blueprint(api, url_prefix='/api')

    @app.get('/api/health')
    def health():
        return jsonify({'status': 'ok', 'service': 'Showroom360 API'})

    return app
