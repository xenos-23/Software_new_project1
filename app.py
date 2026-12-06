import os
import sqlite3
from datetime import date

from flask import Flask, jsonify, render_template, request

from clinic.database import Database
from clinic.services import ClinicService


def create_app(database_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-change-me")
    app.config["DATABASE"] = database_path or os.path.join(app.root_path, "clinic.db")

    database = Database(app.config["DATABASE"])
    database.initialize()
    service = ClinicService(database)

    @app.teardown_appcontext
    def close_database(_error=None):
        database.close()

    @app.route("/")
    def dashboard():
        summary = service.dashboard()
        return render_template("dashboard.html", summary=summary)

    @app.route("/api/doctors")
    def doctors():
        department = request.args.get("department")
        return jsonify(service.list_doctors(department))

    @app.route("/api/departments")
    def departments():
        return jsonify(service.list_departments())

    @app.route("/api/appointments", methods=["GET", "POST"])
    def appointments():
        if request.method == "POST":
            payload = request.get_json(silent=True) or request.form.to_dict()
            try:
                result = service.book_appointment(payload)
                return jsonify(result), 201
            except ValueError as error:
                return jsonify({"error": str(error)}), 400
        return jsonify(service.list_appointments())

    @app.route("/api/appointments/<int:appointment_id>", methods=["PATCH", "DELETE"])
    def appointment_detail(appointment_id):
        if request.method == "DELETE":
            service.cancel_appointment(appointment_id)
            return jsonify({"success": True})
        payload = request.get_json(silent=True) or {}
        if "status" not in payload:
            return jsonify({"error": "Status is required"}), 400
        try:
            result = service.update_appointment_status(appointment_id, payload["status"])
            return jsonify(result)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400

    @app.route("/api/patients", methods=["GET", "POST"])
    def patients():
        if request.method == "POST":
            payload = request.get_json(silent=True) or request.form.to_dict()
            try:
                return jsonify(service.register_patient(payload)), 201
            except ValueError as error:
                return jsonify({"error": str(error)}), 400
        search = request.args.get("search")
        return jsonify(service.list_patients(search))

    @app.route("/api/prescriptions", methods=["GET", "POST"])
    def prescriptions():
        if request.method == "POST":
            payload = request.get_json(silent=True) or request.form.to_dict()
            try:
                return jsonify(service.create_prescription(payload)), 201
            except ValueError as error:
                return jsonify({"error": str(error)}), 400
        return jsonify(service.list_prescriptions())

    @app.route("/api/notifications")
    def notifications():
        return jsonify(service.list_notifications())

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
