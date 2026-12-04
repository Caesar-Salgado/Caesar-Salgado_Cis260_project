import logging
from flask import Flask, jsonify
from redis.exceptions import ResponseError

from Backend.app.config import get_settings
from Backend.app.extensions import get_redis, init_extensions, init_rate_limiter

logger = logging.getLogger(__name__)

def register_blueprints(app: Flask) -> None:
    """Register modular API route blueprints."""
    from Backend.app.routes.alert_routes import bp as alert_bp
    from Backend.app.routes.auth_routes import bp as auth_bp
    from Backend.app.routes.dashboard_routes import bp as dashboard_bp
    from Backend.app.routes.log_routes import bp as log_bp
    from Backend.app.routes.rule_routes import bp as rule_bp
    from Backend.app.routes.scenario_routes import bp as scenario_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(log_bp)
    app.register_blueprint(alert_bp)
    app.register_blueprint(rule_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(scenario_bp)

def register_error_handlers(app: Flask) -> None:
    """Register global JSON error handlers before blueprints load."""
    from werkzeug.exceptions import HTTPException
    from Backend.app.core.errors import AppError

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify({
            "error": error.error_type,
            "message": error.message,
        }), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        return jsonify({
            "error": error.name.replace(" ", ""),
            "message": error.description,
        }), error.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        logger.exception("Unhandled server exception")
        return jsonify({
            "error": "InternalServerError",
            "message": "An unexpected internal error occurred",
        }), 500

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify({
            "error": error.__class__.__name__,
            "message": error.message,
        }), error.status_code

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad Request", "message": str(error)}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not Found", "message": "Resource does not exist"}), 404

    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({"error": "Too Many Requests", "message": str(error.description)}), 429

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Unhandled server exception")
        return jsonify({"error": "Internal Server Error"}), 500


def register_blueprints(app: Flask) -> None:
    from Backend.app.routes.auth_routes import bp as auth_bp
    from Backend.app.routes.log_routes import bp as log_bp
    from Backend.app.routes.scenario_routes import bp as scenario_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(log_bp)
    app.register_blueprint(scenario_bp)



def ensure_consumer_group(app: Flask) -> None:
    r = get_redis()
    stream_key = app.config["STREAM_KEY"]
    group_name = app.config["CONSUMER_GROUP"]

    try:
        r.xgroup_create(name=stream_key, groupname=group_name, id="0", mkstream=True)
        logger.info("Created Redis consumer group '%s' on stream '%s'", group_name, stream_key)
    except ResponseError as exc:
        # Redis raises BUSYGROUP if the group already exists, which is safe to ignore
        if "BUSYGROUP" in str(exc):
            logger.debug("Redis consumer group '%s' already exists", group_name)
        else:
            raise


def cleanup_orphaned_runs() -> None:
    from datetime import datetime, timezone
    from Backend.app.models.scenario_run import ScenarioRun

    orphaned = ScenarioRun.objects(status__in=["pending", "running"])
    count = orphaned.update(
        status="failed",
        error="Interrupted by server restart",
        finished_at=datetime.now(timezone.utc),
    )
    if count:
        logger.warning("Marked %d orphaned scenario run(s) as failed", count)



def start_correlation_engine(app: Flask) -> None:
    """Launch the background correlation worker thread."""
    if app.config.get("TESTING"):
        logger.info("Skipping correlation engine startup in TESTING mode")
        return

    from Backend.app.engine.correlation import CorrelationEngine

    engine = CorrelationEngine(app)
    engine.start()
    app.extensions["correlation_engine"] = engine



def create_app() -> Flask:
    app = Flask(__name__)
    config = get_settings()
    app.config.from_mapping(config.flask_config())
    init_extensions(app)
    register_error_handlers(app)
    init_rate_limiter(app)
    register_blueprints(app)
    ensure_consumer_group(app) 
    cleanup_orphaned_runs() 
    start_correlation_engine(app)
    return app