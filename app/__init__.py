from flask import Flask, session

import re
from urllib.parse import quote, urlunparse


from extension import db, migrate, login_manager
from config import Config
import cloudinary

login_manager.login_view = 'auth.login'

from extension import db, migrate, login_manager, babel

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    def get_locale():
        return session.get('lang', app.config['BABEL_DEFAULT_LOCALE'])


    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    babel.init_app(app, locale_selector=get_locale)


    # Initialize Cloudinary using app config
    cloudinary.config(
        cloud_name=app.config["CLOUDINARY_CLOUD_NAME"],
        api_key=app.config["CLOUDINARY_API_KEY"],
        api_secret=app.config["CLOUDINARY_API_SECRET"],
        secure=True
    )

    @app.template_filter("google_embed")
    def google_embed_filter(url, fallback_location=""):
        def build_maps_url(query_val, zoom=16):
            host = ".".join(["maps", "google", "com"])
            return f"https://{host}/maps?q={query_val}&z={zoom}&output=embed"

        if not url:
            return build_maps_url(quote(fallback_location), zoom=15)

        if "/maps/embed" in url or "output=embed" in url:
            return url

        # Extract exact pin coordinates (!3dLAT!4dLNG) or view center (@LAT,LNG)
        pin_coords = re.search(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", url)
        view_coords = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", url)

        if pin_coords:
            return build_maps_url(f"{pin_coords.group(1)},{pin_coords.group(2)}", zoom=16)
        elif view_coords:
            return build_maps_url(f"{view_coords.group(1)},{view_coords.group(2)}", zoom=16)

        return build_maps_url(quote(fallback_location), zoom=15)
    
    
    from app.models.event import Event, Schedule, Book
    from app.models.user import User
    from app.models.auth_token import AuthToken
    from app.models.expert_model import Knowledge, Category, Question

    with app.app_context():
        db.create_all()

    from app.routes.auth import auth
    from app.routes.main import main
    from app.routes.event_cate import main
    from app.routes.expert import main
    from app.routes.chatbot import main

    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(main, url_prefix="/")
    

    return app