from flask import Flask, jsonify
from config import Config
from routes import register_blueprints


def create_app():
    app = Flask(__name__, static_folder="static")
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    register_blueprints(app)

    # serve the static web UI at /web
    @app.route('/')
    def web_ui():
        return app.send_static_file('web/index.html')

    @app.route("/")
    def health():
        return jsonify({"status": "ok", "service": "mini_ecom"}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
