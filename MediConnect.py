
import sqlite3
from datetime import datetime

DATABASE = "mediconnect.db"


def connect():
    return sqlite3.connect(DATABASE)


def create_tables():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                phone TEXT NOT NULL,
                available INTEGER DEFAULT 1
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                phone TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_time TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                FOREIGN KEY(patient_id) REFERENCES patients(id),
                FOREIGN KEY(doctor_id) REFERENCES doctors(id)
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                is_read INTEGER DEFAULT 0
            )
        """)


def notify(message):
    with connect() as db:
        db.execute(
            "INSERT INTO notifications (message, created_at) VALUES (?, ?)",
            (message, datetime.now().isoformat(timespec="seconds"))
        )
    print(f"\n[NOTIFICATION] {message}")


def add_doctor():
    name = input("Doctor name: ").strip()
    specialization = input("Specialization: ").strip()
    phone = input("Phone: ").strip()

    if not all((name, specialization, phone)):
        print("All fields are required.")
        return

    with connect() as db:
        db.execute(
            """INSERT INTO doctors (name, specialization, phone)
               VALUES (?, ?, ?)""",
            (name, specialization, phone)
        )

    print("Doctor registered successfully.")


def register_patient():
    name = input("Patient name: ").strip()
    phone = input("Phone: ").strip()

    try:
        age = int(input("Age: "))
        if not 1 <= age <= 120:
            raise ValueError
    except ValueError:
        print("Enter a valid age between 1 and 120.")
        return

    if not name or not phone:
        print("Name and phone are required.")
        return

    with connect() as db:
        db.execute(
            "INSERT INTO patients (name, age, phone) VALUES (?, ?, ?)",
            (name, age, phone)
        )

    print("Patient registered successfully.")


def view_doctors():
    with connect() as db:
        rows = db.execute(
            "SELECT id, name, specialization, phone FROM doctors"
        ).fetchall()

    print("\n--- DOCTORS ---")
    if not rows:
        print("No doctors found.")
        return

    for doctor in rows:
        print(
            f"ID: {doctor[0]} | {doctor[1]} | "
            f"{doctor[2]} | Phone: {doctor[3]}"
        )


def view_patients():
    with connect() as db:
        rows = db.execute(
            "SELECT id, name, age, phone FROM patients"
        ).fetchall()

    print("\n--- PATIENTS ---")
    if not rows:
        print("No patients found.")
        return

    for patient in rows:
        print(
            f"ID: {patient[0]} | {patient[1]} | "
            f"Age: {patient[2]} | Phone: {patient[3]}"
        )


def book_appointment():
    view_patients()
    view_doctors()

    try:
        patient_id = int(input("Patient ID: "))
        doctor_id = int(input("Doctor ID: "))
        appointment_time = datetime.strptime(
            input("Appointment (YYYY-MM-DD HH:MM): ").strip(),
            "%Y-%m-%d %H:%M"
        )

        if appointment_time <= datetime.now():
            print("Appointment must be in the future.")
            return

    except ValueError:
        print("Invalid ID or date format.")
        return

    reason = input("Reason for appointment: ").strip()
    if not reason:
        print("Appointment reason is required.")
        return

    time_text = appointment_time.strftime("%Y-%m-%d %H:%M")

    with connect() as db:
        patient = db.execute(
            "SELECT name FROM patients WHERE id = ?", (patient_id,)
        ).fetchone()

        doctor = db.execute(
            "SELECT name FROM doctors WHERE id = ? AND available = 1",
            (doctor_id,)
        ).fetchone()

        if not patient or not doctor:
            print("Invalid patient or unavailable doctor.")
            return

        conflict = db.execute("""
            SELECT id FROM appointments
            WHERE doctor_id = ?
              AND appointment_time = ?
              AND status IN ('Pending', 'Confirmed')
        """, (doctor_id, time_text)).fetchone()

        if conflict:
            print("Doctor already has an appointment at that time.")
            return

        db.execute("""
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_time, reason)
            VALUES (?, ?, ?, ?)
        """, (patient_id, doctor_id, time_text, reason))

    notify(
        f"Appointment requested with Dr. {doctor[0]} "
        f"for {time_text}. Status: Pending."
    )


def view_appointments():
    with connect() as db:
        rows = db.execute("""
            SELECT a.id, p.name, d.name, a.appointment_time,
                   a.reason, a.status
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            ORDER BY a.appointment_time
        """).fetchall()

    print("\n--- APPOINTMENTS ---")
    if not rows:
        print("No appointments found.")
        return

    for a in rows:
        print(
            f"ID: {a[0]} | Patient: {a[1]} | Doctor: {a[2]} | "
            f"Time: {a[3]} | Reason: {a[4]} | Status: {a[5]}"
        )


def update_appointment():
    view_appointments()

    try:
        appointment_id = int(input("Appointment ID: "))
    except ValueError:
        print("Invalid appointment ID.")
        return

    status = input(
        "New status (Pending/Confirmed/Completed/Cancelled): "
    ).strip().title()

    if status not in {"Pending", "Confirmed", "Completed", "Cancelled"}:
        print("Invalid status.")
        return

    with connect() as db:
        appointment = db.execute("""
            SELECT p.name, d.name, appointment_time
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            WHERE a.id = ?
        """, (appointment_id,)).fetchone()

        if not appointment:
            print("Appointment not found.")
            return

        db.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status, appointment_id)
        )

    notify(
        f"Appointment #{appointment_id} for {appointment[0]} "
        f"with Dr. {appointment[1]} is now {status}."
    )


def view_notifications():
    with connect() as db:
        rows = db.execute("""
            SELECT id, message, created_at, is_read
            FROM notifications ORDER BY id DESC
        """).fetchall()

        if not rows:
            print("No notifications.")
            return

        for row in rows:
            print(
                f"#{row[0]} | {row[2]} | "
                f"{row[1]} | Read: {bool(row[3])}"
            )

        db.execute("UPDATE notifications SET is_read = 1")


def main():
    create_tables()

    while True:
        print("""
========== MEDICONNECT ==========
1. Register Doctor
2. Register Patient
3. View Doctors
4. View Patients
5. Book Appointment
6. View Appointments
7. Update Appointment Status
8. View Notifications
9. Exit
=================================
""")

        choice = input("Select an option: ").strip()

        actions = {
            "1": add_doctor,
            "2": register_patient,
            "3": view_doctors,
            "4": view_patients,
            "5": book_appointment,
            "6": view_appointments,
            "7": update_appointment,
            "8": view_notifications,
        }

        if choice == "9":
            print("Thank you for using MediConnect!")
            break

        action = actions.get(choice)
        if action:
            try:
                action()
            except sqlite3.Error as error:
                print("Database error:", error)
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
