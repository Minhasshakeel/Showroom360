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

    jwt_secret = os.getenv('JWT_SECRET_KEY')
    if not jwt_secret:
        if os.getenv('FLASK_ENV') == 'production':
            raise RuntimeError('JWT_SECRET_KEY must be configured in production.')
        jwt_secret = 'local-development-only-change-this-secret'

    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={'pool_pre_ping': True},
        JWT_SECRET_KEY=jwt_secret,
        JSON_SORT_KEYS=False,
    )
    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)
    origins = [x.strip() for x in os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',') if x.strip()]
    CORS(app, resources={r'/api/*': {'origins': origins}})

    from . import models
    from .routes import api
    app.register_blueprint(api, url_prefix='/api')

    @app.get('/api/health')
    def health():
        return jsonify({'status': 'ok', 'service': 'Showroom360 API'})

    # Bootstrap tables for the first deployment. Use Flask-Migrate for later schema changes.
    with app.app_context():
        db.create_all()

    return app
