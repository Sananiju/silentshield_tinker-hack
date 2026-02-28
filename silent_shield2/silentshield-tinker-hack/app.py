import sqlite3
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, Response, jsonify
from datetime import datetime

app = Flask(__name__)
DB_NAME = "local_storage.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS local_logs 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, 
             event_type TEXT, 
             lat TEXT, 
             lng TEXT, 
             notes TEXT, 
             timestamp DATETIME)''')
        conn.commit()

@app.route('/')
def index():
    return render_template('login.html')

# NEW: Route to receive real GPS data from the frontend
@app.route('/log_emergency', methods=['POST'])
def log_emergency():
    data = request.get_json()
    lat = str(data.get('lat'))
    lng = str(data.get('lng'))
    event = "Stealth Activation"
    
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO local_logs (event_type, lat, lng, notes, timestamp) VALUES (?, ?, ?, ?, ?)",
                     (event, lat, lng, "Auto-captured real location", datetime.now()))
        conn.commit()
    return jsonify({"status": "location_stored"}), 200

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    with sqlite3.connect(DB_NAME) as conn:
        if request.method == 'POST':
            log_id = request.form.get('id')
            new_notes = request.form.get('notes')
            conn.execute("UPDATE local_logs SET notes = ? WHERE id = ?", (new_notes, log_id))
            conn.commit()
        
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM local_logs ORDER BY timestamp DESC")
        logs = cursor.fetchall()
    return render_template('dashboard.html', logs=logs)

@app.route('/export')
def export_csv():
    def generate():
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM local_logs")
            data = io.StringIO()
            writer = csv.writer(data)
            writer.writerow(['ID', 'Event Type', 'Latitude', 'Longitude', 'Notes', 'Timestamp'])
            yield data.getvalue()
            data.seek(0)
            data.truncate(0)
            for row in cursor.fetchall():
                writer.writerow(row)

                
                yield data.getvalue()
                data.seek(0)
                data.truncate(0)

    return Response(generate(), mimetype='text/csv', headers={"Content-disposition": "attachment; filename=shield_evidence.csv"})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)