from flask import Flask
from flask_socketio import SocketIO
from .config import Config

socketio = SocketIO(async_mode="threading")

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
    if test_config:
        app.config.update(test_config)
    Config.DB_PATH = app.config["DB_PATH"]
    from . import db, auth, lifecycle
    db.init_db()
    auth.bootstrap_admin(app.config)
    from .routes import bp
    from .admin import bp as admin_bp
    app.register_blueprint(bp); app.register_blueprint(auth.bp); app.register_blueprint(admin_bp)
    socketio.init_app(app)

    @app.after_request
    def headers(r):
        r.headers.setdefault("X-Content-Type-Options", "nosniff")
        r.headers.setdefault("X-Frame-Options", "DENY")
        r.headers.setdefault("Referrer-Policy", "no-referrer")
        return r

    if not app.testing and app.config["IDLE_BURN_MIN"] > 0:
        def sweeper():
            while True:
                socketio.sleep(30)
                with app.app_context():
                    try:
                        lifecycle.idle_sweep(app.config)
                    except Exception:
                        pass
        socketio.start_background_task(sweeper)
    return app
