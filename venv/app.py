from flask import Flask, render_template, request, redirect, session
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key = "hospital_secret_key"

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Charan@2006", 
    database="clinicManagementSystem"
)

# ================= LOGIN =================

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        cursor = db.cursor()

        if role == "doctor":
            cursor.execute("""
                SELECT DoctorID FROM Doctor WHERE DoctorUsername=%s AND DoctorPassword=%s
            """, (username, password))
            result = cursor.fetchone()
            if result:
                session["doctor"] = result[0]
                return redirect("/doctor")

        elif role == "patient":
            cursor.execute("""
                SELECT PatientID FROM Patient WHERE PatientUsername=%s AND PatientPassword=%s
            """, (username, password))
            result = cursor.fetchone()
            if result:
                session["patient"] = result[0]
                return redirect("/patient")

        return "Invalid Login"
    
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ================= DOCTOR DASHBOARD =================

@app.route("/doctor")
def doctor_dashboard():
    if "doctor" not in session:
        return redirect("/")

    doctor_id = session["doctor"]
    cursor = db.cursor()

    cursor.execute("""
        SELECT A.AppointmentID, P.PatientID, P.Name, A.AppointmentDateTime, A.Status
        FROM Appointment A
        JOIN Patient P ON A.PatientID = P.PatientID
        WHERE A.DoctorID = %s
        ORDER BY A.AppointmentDateTime DESC
    """, (doctor_id,))
    
    appointments = cursor.fetchall()
    return render_template("doctor.html", appointments=appointments)

# ================= ADD MEDICAL RECORD =================

@app.route("/write/<int:patient_id>")
def write_record(patient_id):
    if "doctor" not in session:
        return redirect("/")
    return render_template("diagnosis.html", patient_id=patient_id)

@app.route("/add_record", methods=["POST"])
def add_record():
    if "doctor" not in session:
        return redirect("/")

    doctor_id = session["doctor"]
    patient_id = request.form["patient_id"]
    diagnosis = request.form["diagnosis"]
    notes = request.form["notes"]

    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO MedicalRecord (PatientID, DoctorID, RecordDate, Diagnosis, Notes)
        VALUES (%s, %s, %s, %s, %s)
    """, (patient_id, doctor_id, date.today(), diagnosis, notes))

    cursor.execute("""
        UPDATE Appointment SET Status='Completed'
        WHERE PatientID=%s AND DoctorID=%s AND Status='Scheduled'
        ORDER BY AppointmentDateTime ASC LIMIT 1
    """, (patient_id, doctor_id))

    db.commit()
    return redirect("/doctor")

# ================= PATIENT DASHBOARD =================

@app.route("/patient")
def patient_dashboard():
    if "patient" not in session:
        return redirect("/")

    patient_id = session["patient"]
    cursor = db.cursor()

    cursor.execute("""
        SELECT Diagnosis, Notes, RecordDate
        FROM MedicalRecord
        WHERE PatientID=%s ORDER BY RecordDate DESC
    """, (patient_id,))
    
    records = cursor.fetchall()
    return render_template("patient.html", records=records)


if __name__ == "__main__":
    app.run(debug=True)
