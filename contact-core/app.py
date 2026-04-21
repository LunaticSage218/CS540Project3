import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "/data/contacts_core.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS contacts
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  phone TEXT NOT NULL)''')
    conn.commit()
    conn.close()

@app.route('/contacts', methods=['GET'])
def get_contacts():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, phone FROM contacts")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"id": r[0], "name": r[1], "phone": r[2]} for r in rows])

@app.route('/contacts', methods=['POST'])
def create_contact():
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO contacts (name, phone) VALUES (?, ?)",
              (data['name'], data['phone']))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({"id": new_id}), 201

@app.route('/contacts/<int:id>', methods=['PUT'])
def update_contact(id):
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE contacts SET name=?, phone=? WHERE id=?",
              (data['name'], data['phone'], id))
    conn.commit()
    conn.close()
    return '', 204

@app.route('/contacts/<int:id>', methods=['DELETE'])
def delete_contact(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM contacts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return '', 204

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001)