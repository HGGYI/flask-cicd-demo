import os
import platform
import socket
from datetime import datetime, timezone
from flask import Flask, jsonify, request


def create_app():
    """Create and configure the Flask application instance."""
    flask_app = Flask(__name__)

    def get_meta():
        return {
            "version": os.environ.get("APP_VERSION", "v1.0.0"),
            "env": os.environ.get("DEPLOY_ENV", "production"),
            "track": os.environ.get("DEPLOY_TRACK", "stable"),
        }

    @flask_app.route("/")
    def index():
        meta = get_meta()
        return jsonify(
            message="Hello from Dockerized Flask CI/CD Demo!",
            version=meta["version"],
            track=meta["track"],
            env=meta["env"],
            hostname=socket.gethostname(),
        ), 200

    @flask_app.route("/health")
    def health():
        meta = get_meta()
        return jsonify(
            status="healthy",
            version=meta["version"],
            track=meta["track"],
        ), 200

    @flask_app.route("/api/info")
    def info():
        meta = get_meta()
        return jsonify(
            service="flask-cicd-demo",
            version=meta["version"],
            track=meta["track"],
            python_version=platform.python_version(),
            timestamp=datetime.now(timezone.utc).isoformat(),
        ), 200

    @flask_app.route("/api/calculate", methods=["POST"])
    def calculate():
        meta = get_meta()
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Request body must be valid JSON object"), 400

        a = data.get("a")
        b = data.get("b")
        op = data.get("op")

        if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            return jsonify(error="Fields 'a' and 'b' must be numeric values"), 400

        ops = {
            "add": lambda x, y: x + y,
            "sub": lambda x, y: x - y,
            "mul": lambda x, y: x * y,
            "div": lambda x, y: x / y,
        }
        if op not in ops:
            return jsonify(error="Field 'op' must be one of: add, sub, mul, div"), 400
        if op == "div" and b == 0:
            return jsonify(error="Division by zero is not allowed"), 400

        result = ops[op](a, b)
        return jsonify(result=result, op=op, version=meta["version"]), 200

    return flask_app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
