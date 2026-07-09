from flask import Flask, jsonify
from config import Config
from app.extensions import db, migrate, jwt, cors
import logging
from werkzeug.exceptions import HTTPException
from flasgger import Swagger

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    swagger = Swagger(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload: dict) -> bool:
        from app.models import TokenBlocklist
        jti = jwt_payload["jti"]
        token = db.session.query(TokenBlocklist.id).filter_by(jti=jti).scalar()
        return token is not None

    # Ensure upload folder exists
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints
    from app.controllers.auth_controller import auth_bp
    from app.controllers.user_controller import user_bp, department_bp
    from app.controllers.ticket_controller import ticket_bp
    from app.controllers.dashboard_controller import dashboard_bp
    from app.controllers.attachment_controller import attachment_bp
    from app.controllers.reports_controller import reports_bp
    from app.controllers.notification_controller import notification_bp

    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    app.register_blueprint(user_bp, url_prefix='/api/v1/users')
    app.register_blueprint(department_bp, url_prefix='/api/v1/departments')
    app.register_blueprint(ticket_bp, url_prefix='/api/v1/tickets')
    app.register_blueprint(dashboard_bp, url_prefix='/api/v1/dashboard')
    app.register_blueprint(attachment_bp, url_prefix='/api/v1/attachments')
    app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')
    app.register_blueprint(notification_bp, url_prefix='/api/v1/notifications')

    # Centralized exception handling
    @app.errorhandler(Exception)
    def handle_exception(e):
        # pass through HTTP errors
        if isinstance(e, HTTPException):
            return jsonify(error=str(e.description)), e.code
            
        # log unexpected errors
        logging.exception(e)
        return jsonify(error="An unexpected error occurred."), 500

    return app
