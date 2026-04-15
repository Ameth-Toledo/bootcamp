from flask import Flask, send_from_directory

from backend.src.infrastructure.routes.songs import songs_bp
from backend.src.infrastructure.routes.player import player_bp


def create_app() -> Flask:
    app = Flask(__name__, static_folder='.', static_url_path='')

    app.register_blueprint(songs_bp)
    app.register_blueprint(player_bp)

    @app.route('/')
    def index():
        return send_from_directory('.', 'index.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)