from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from base.models.usuarios_model import Usuario


usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.get("/login")
def login_page():
    return render_template("auth.html")


@usuarios_bp.post("/register")
def register():
    errors = Usuario.validate_registration(request.form)
    if errors:
        for msg in errors.values():
            flash(msg, "danger")
        return redirect(url_for("usuarios.login_page"))

    user_id = Usuario.create(
        {
            "first_name": request.form["first_name"].strip(),
            "last_name": request.form["last_name"].strip(),
            "email": request.form["email"].strip().lower(),
            "password_hash": Usuario.hash_password(request.form["password"]),
        }
    )
    session["user_id"] = user_id
    flash("Registro exitoso.", "success")
    return redirect(url_for("usuarios.dashboard"))


@usuarios_bp.post("/login")
def login():
    errors = Usuario.validate_login(request.form)
    if errors:
        flash(next(iter(errors.values())), "danger")
        return redirect(url_for("usuarios.login_page"))
    user = Usuario.find_by_email(request.form["email"].strip().lower())
    session["user_id"] = user.id
    flash("Bienvenido de nuevo.", "success")
    return redirect(url_for("usuarios.dashboard"))


@usuarios_bp.get("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("usuarios.login_page"))


@usuarios_bp.get("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Debes iniciar sesión.", "warning")
        return redirect(url_for("usuarios.login_page"))
    return render_template("dashboard.html")


