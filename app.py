import os
import mysql.connector
from flask import Flask, render_template, request, redirect, session, flash
import base64
from io import BytesIO
from PIL import Image


app = Flask(__name__)
app.secret_key = "hms_secret_key"

def get_db():
    return mysql.connector.connect(
        host="reseau.proxy.rlwy.net",
        user="root",
        password="KFmCtAxXyOlQUsrYneRqlFGPwLVhePhK",
        database="hms",
        port=31356,
        ssl_disabled=True
    )


# ---------------- LOGIN ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()
        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT id, username, password, role FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()
        cursor.close()
        db.close()

        if user:
            if user[3] != 'patient':
                error = "Accès réservé aux patients. Utilisez l'application bureau."
            else:
                session['user_id'] = user[0]
                session['user'] = user[1]
                session['role'] = user[3]
                return redirect('/patient_dashboard')
        else:
            error = "Identifiants incorrects. Veuillez réessayer."

    return render_template('login.html', error=error)


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    success = None
    if request.method == 'POST':
        nom = request.form['nom']
        age = request.form['age']
        email = request.form.get('email')
        telephone = request.form['telephone']
        username = request.form['username']
        password = request.form['password']
        confirm = request.form['confirm']

        if password != confirm:
            error = "Les mots de passe ne correspondent pas."
        else:
            db = get_db()
            cursor = db.cursor()

            # Vérifier si username existe déjà
            cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
            existing = cursor.fetchone()

            if existing:
                error = "Ce nom d'utilisateur est déjà pris."
                cursor.close()
                db.close()
            else:
                try:
                    # Créer l'utilisateur
                    cursor.execute(
                        "INSERT INTO users (username, password, role,email) VALUES (%s, %s, 'patient', %s)",
                        (username, password,email)
                    )
                    user_id = cursor.lastrowid

                    # Créer le profil patient
                    cursor.execute(
                        "INSERT INTO patients (nom, age, telephone, user_id) VALUES (%s, %s, %s, %s)",
                        (nom, age, telephone, user_id)
                    )
                    db.commit()
                    cursor.close()
                    db.close()
                    success = "Compte créé avec succès ! Vous pouvez maintenant vous connecter."
                except Exception as e:
                    error = f"Erreur lors de la création du compte : {e}"
                    cursor.close()
                    db.close()

    return render_template('register.html', error=error, success=success)


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# ---------------- PATIENT DASHBOARD ----------------
@app.route('/patient_dashboard')
def patient_dashboard():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()

    # Infos patient
    cursor.execute("SELECT * FROM patients WHERE user_id = %s", (session['user_id'],))
    patient = cursor.fetchone()

    appointments = []
    bills = []

    if patient:
        patient_id = patient[0]

        # Rendez-vous
        cursor.execute("""
            SELECT a.id, d.nom, d.specialite, a.appointment_date, a.appointment_time, a.status, u.photo
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            LEFT JOIN users u ON d.user_id = u.id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC
            LIMIT 5
        """, (patient_id,))
        appointments = cursor.fetchall()

        # Factures
        cursor.execute("""
            SELECT * FROM bills WHERE patient_name = %s ORDER BY id DESC LIMIT 5
        """, (patient[1],))
        bills = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'patient_dashboard.html',
        username=session['user'],
        patient=patient,
        appointments=appointments,
        bills=bills
    )


# ---------------- PATIENT APPOINTMENTS ----------------
@app.route('/patient_appointments')
def patient_appointments():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id FROM patients WHERE user_id = %s", (session['user_id'],))
    patient = cursor.fetchone()

    appointments = []
    all_doctors = []

    if patient:
        cursor.execute("""
            SELECT a.id, d.nom, d.specialite, a.appointment_date, a.appointment_time, a.status, u.photo
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            LEFT JOIN users u ON d.user_id = u.id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC
        """, (patient[0],))
        appointments = cursor.fetchall()

    cursor.execute("SELECT id, nom, specialite FROM doctors")
    all_doctors = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'patient_appointments.html',
        appointments=appointments,
        doctors=all_doctors,
        username=session['user']
    )



@app.route('/patient_add_appointment', methods=['POST'])
def patient_add_appointment():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()

    # On récupère l'ID du patient
    cursor.execute("SELECT id FROM patients WHERE user_id = %s", (session['user_id'],))
    patient_data = cursor.fetchone()

    if patient_data:
        patient_id = patient_data[0]
        doctor_id = request.form['doctor_id']
        date = request.form['date']
        time = request.form['time']

        # On insère le rendez-vous avec le statut 'En attente'
        cursor.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, status) VALUES (%s, %s, %s, %s, %s)",
            (patient_id, doctor_id, date, time, 'En attente')
        )
        db.commit()

        # NOTE : On ne traite pas l'envoi de mail ici car c'est 
        # l'application Desktop qui s'en chargera lors de la confirmation.

    cursor.close()
    db.close()
    return redirect('/patient_appointments')



@app.route('/patient_add_appointmentXXXXXXX', methods=['POST'])
def patient_add_appointmentXXXXXXXXXX():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()

    # On récupère l'email et le nom du patient
    cursor.execute("""
        SELECT p.id, p.nom, u.email 
        FROM patients p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.user_id = %s
    """, (session['user_id'],))
    patient_data = cursor.fetchone()

    if patient_data:
        patient_id, patient_nom, patient_email = patient_data
        doctor_id = request.form['doctor_id']
        date = request.form['date']
        time = request.form['time']

        cursor.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, status) VALUES (%s, %s, %s, %s, %s)",
            (patient_id, doctor_id, date, time, 'En attente')
        )
        db.commit()

        # Récupérer nom du docteur pour l'email
        cursor.execute("SELECT nom FROM doctors WHERE id = %s", (doctor_id,))
        doc_nom = cursor.fetchone()[0]

        # Envoyer l'email de notification
        if patient_email:
            send_appointment_email(patient_email, patient_nom, doc_nom, date, time, "En attente de confirmation")

    cursor.close()
    db.close()
    return redirect('/patient_appointments')

# ---------------- PATIENT BILLS ----------------
@app.route('/patient_bills')
def patient_bills():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT nom FROM patients WHERE user_id = %s", (session['user_id'],))
    patient = cursor.fetchone()

    bills = []
    if patient:
        cursor.execute(
            "SELECT * FROM bills WHERE patient_name = %s ORDER BY id DESC",
            (patient[0],)
        )
        bills = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'patient_bills.html',
        bills=bills,
        username=session['user']
    )


# ---------------- PATIENT PROFILE ----------------
@app.route('/patient_profile', methods=['GET', 'POST'])
def patient_profile():
    if 'user' not in session or session['role'] != 'patient':
        return redirect('/')

    db = get_db()
    cursor = db.cursor()
    success = None

    if request.method == 'POST':
        nom = request.form['nom']
        age = request.form['age']
        email = request.form.get('email')
        telephone = request.form['telephone']
        
        # Gestion de la photo
        photo_b64 = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file.filename != '':
                # Redimensionner l'image pour économiser de l'espace
                img = Image.open(file)
                img.thumbnail((200, 200)) # Taille max 200x200
                buffered = BytesIO()
                img.save(buffered, format="JPEG")
                photo_b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

        try:
            cursor.execute("UPDATE users SET email=%s WHERE id=%s", (email, session['user_id']))
            if photo_b64:
                cursor.execute("UPDATE patients SET nom=%s, age=%s, telephone=%s, photo=%s WHERE user_id=%s",
                               (nom, age, telephone, photo_b64, session['user_id']))
            else:
                cursor.execute("UPDATE patients SET nom=%s, age=%s, telephone=%s WHERE user_id=%s",
                               (nom, age, telephone, session['user_id']))
            db.commit()
            success = "Profil mis à jour !"
        except Exception as e:
            print(e)

    cursor.execute("""
        SELECT p.*, u.email 
        FROM patients p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.user_id = %s
    """, (session['user_id'],))
    patient = cursor.fetchone()
    cursor.close()
    db.close()
    return render_template('patient_profile.html', patient=patient, username=session['user'], success=success)

# ---------------- RUN ----------------
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
