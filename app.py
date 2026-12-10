
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection, create_table
from validation import validate_patient
from ai_service import generate_health_remarks
from datetime import datetime

app = Flask(__name__)
app.secret_key = "healthai-development-key"

create_table()


def format_dob(dob):
    try:
        return datetime.strptime(dob, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return dob


@app.route("/")
def home():
    conn = get_connection()

    # Total patients
    total_patients = conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    # Valid saved records
    valid_records = conn.execute("""
        SELECT COUNT(*) FROM patients
        WHERE email IS NOT NULL
        AND dob IS NOT NULL
        AND glucose > 0
        AND haemoglobin > 0
        AND cholesterol > 0
    """).fetchone()[0]

    # Recent five patients
    recent_patients = conn.execute("""
        SELECT * FROM patients
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_patients=total_patients,
        valid_records=valid_records,
        recent_patients=recent_patients
    )


@app.route("/add-patient", methods=["GET", "POST"])
def add_patient():
    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        dob = format_dob(request.form.get("dob", "").strip())
        email = request.form.get("email", "").strip()
        glucose = request.form.get("glucose", "").strip()
        haemoglobin = request.form.get("haemoglobin", "").strip()
        cholesterol = request.form.get("cholesterol", "").strip()

        is_valid, message = validate_patient(
            email, dob, glucose, haemoglobin, cholesterol
        )

        if not is_valid:
            flash(message)
            return redirect(url_for("add_patient"))

        if not full_name:
            flash("Full name is required.")
            return redirect(url_for("add_patient"))

        # Generate AI health remarks
        remarks = generate_health_remarks(
            float(glucose),
            float(haemoglobin),
            float(cholesterol)
        )

        conn = get_connection()

        conn.execute("""
            INSERT INTO patients
            (full_name, dob, email, glucose, haemoglobin,
             cholesterol, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            full_name,
            dob,
            email,
            float(glucose),
            float(haemoglobin),
            float(cholesterol),
            remarks
        ))

        conn.commit()
        conn.close()

        flash("Patient added successfully with AI remarks!")
        return redirect(url_for("patients"))

    return render_template("add_patient.html")


@app.route("/patients")
def patients():
    conn = get_connection()

    records = conn.execute(
        "SELECT * FROM patients ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("patients.html", patients=records)


@app.route("/edit-patient/<int:patient_id>", methods=["GET", "POST"])
def edit_patient(patient_id):
    conn = get_connection()

    patient = conn.execute(
        "SELECT * FROM patients WHERE id = ?",
        (patient_id,)
    ).fetchone()

    if patient is None:
        conn.close()
        return "Patient not found", 404

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        dob = format_dob(request.form.get("dob", "").strip())
        email = request.form.get("email", "").strip()
        glucose = request.form.get("glucose", "").strip()
        haemoglobin = request.form.get("haemoglobin", "").strip()
        cholesterol = request.form.get("cholesterol", "").strip()

        is_valid, message = validate_patient(
            email, dob, glucose, haemoglobin, cholesterol
        )

        if not is_valid:
            conn.close()
            flash(message)
            return redirect(
                url_for("edit_patient", patient_id=patient_id)
            )

        if not full_name:
            conn.close()
            flash("Full name is required.")
            return redirect(
                url_for("edit_patient", patient_id=patient_id)
            )

        # Regenerate AI remarks after editing blood values
        remarks = generate_health_remarks(
            float(glucose),
            float(haemoglobin),
            float(cholesterol)
        )

        conn.execute("""
            UPDATE patients
            SET full_name = ?, dob = ?, email = ?,
                glucose = ?, haemoglobin = ?, cholesterol = ?,
                remarks = ?
            WHERE id = ?
        """, (
            full_name,
            dob,
            email,
            float(glucose),
            float(haemoglobin),
            float(cholesterol),
            remarks,
            patient_id
        ))

        conn.commit()
        conn.close()

        flash("Patient updated successfully!")
        return redirect(url_for("patients"))

    conn.close()

    return render_template("edit_patient.html", patient=patient)


@app.route("/delete-patient/<int:patient_id>", methods=["POST"])
def delete_patient(patient_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM patients WHERE id = ?",
        (patient_id,)
    )

    conn.commit()
    conn.close()

    flash("Patient deleted successfully!")
    return redirect(url_for("patients"))


if __name__ == "__main__":
    app.run(debug=True)
