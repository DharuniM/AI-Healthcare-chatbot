from flask import Flask
from config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inject current_user into all templates
    from app.services.auth_service import get_current_user
    @app.context_processor
    def inject_user():
        return dict(current_user=get_current_user())

    # Register Blueprints
    from app.routes.main_routes import main
    from app.routes.auth_routes import auth_bp
    from app.routes.user_routes import user_bp
    from app.routes.super_admin_routes import super_admin_bp
    from app.routes.hospital_routes import hospital_bp
    from app.routes.doctor_routes import doctor_bp

    app.register_blueprint(main)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(super_admin_bp, url_prefix='/super_admin')
    app.register_blueprint(hospital_bp, url_prefix='/hospital')
    app.register_blueprint(doctor_bp, url_prefix='/doctor')

    return app
