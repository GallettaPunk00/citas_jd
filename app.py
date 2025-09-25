import os
from flask import Flask, render_template


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="base/templates",
        static_folder="base/static",
    )

    app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    @app.get("/")
    def index():
        return render_template("base.html")

    @app.get("/auth")
    def auth():
        return render_template("auth.html")

    # Blueprints
    from base.controllers.usuarios import usuarios_bp
    from base.controllers.viajes import viajes_bp

    app.register_blueprint(usuarios_bp)
    app.register_blueprint(viajes_bp)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)