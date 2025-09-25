from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from base.models.viaje_model import Viaje


viajes_bp = Blueprint("viajes", __name__)


def require_login():
    if "user_id" not in session:
        flash("Debes iniciar sesión.", "warning")
        return False
    return True


@viajes_bp.get("/travels")
def dashboard():
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    data = Viaje.list_for_dashboard(session["user_id"])
    return render_template("dashboard.html", trips_mine=data["mine"], trips_others=data["others"])


@viajes_bp.get("/addtrip")
def add_trip_page():
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    return render_template("add_trip.html")


@viajes_bp.post("/addtrip")
def add_trip():
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    errors = Viaje.validate(request.form)
    if errors:
        for msg in errors.values():
            flash(msg, "danger")
        return redirect(url_for("viajes.add_trip_page"))
    Viaje.create(
        {
            "destination": request.form["destination"].strip(),
            "description": request.form["description"].strip(),
            "start_date": request.form["start_date"],
            "end_date": request.form["end_date"],
            "creator_id": session["user_id"],
        }
    )
    flash("Viaje creado.", "success")
    return redirect(url_for("viajes.dashboard"))


@viajes_bp.get("/view/<int:trip_id>")
def view_trip(trip_id: int):
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    trip = Viaje.find(trip_id)
    if not trip:
        flash("Viaje no encontrado.", "warning")
        return redirect(url_for("viajes.dashboard"))
    return render_template("view_trip.html", trip=trip)


@viajes_bp.post("/join/<int:trip_id>")
def join_trip(trip_id: int):
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    Viaje.join(trip_id, session["user_id"])
    return redirect(url_for("viajes.dashboard"))


@viajes_bp.post("/cancel/<int:trip_id>")
def cancel_join(trip_id: int):
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    Viaje.cancel_join(trip_id, session["user_id"])
    return redirect(url_for("viajes.dashboard"))


@viajes_bp.post("/delete/<int:trip_id>")
def delete_trip(trip_id: int):
    if not require_login():
        return redirect(url_for("usuarios.login_page"))
    Viaje.delete(trip_id, session["user_id"])
    return redirect(url_for("viajes.dashboard"))


