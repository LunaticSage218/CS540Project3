import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "/data/addresses.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS addresses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  contact_id INTEGER NOT NULL,
                  address TEXT NOT NULL,
                  UNIQUE(contact_id))''')   # one address per contact for simplicity
    conn.commit()
    conn.close()

@app.route('/addresses', methods=['GET'])
def get_addresses():
    contact_id = request.args.get('contact_id')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if contact_id:
        c.execute("SELECT id, contact_id, address FROM addresses WHERE contact_id=?", (contact_id,))
    else:
        c.execute("SELECT id, contact_id, address FROM addresses")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"id": r[0], "contact_id": r[1], "address": r[2]} for r in rows])

@app.route('/addresses', methods=['POST'])
def create_address():
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO addresses (contact_id, address) VALUES (?, ?)",
              (data['contact_id'], data['address']))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({"id": new_id}), 201

@app.route('/addresses/<int:id>', methods=['PUT'])
def update_address(id):
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE addresses SET address=? WHERE id=?", (data['address'], id))
    conn.commit()
    conn.close()
    return '', 204

@app.route('/addresses/<int:id>', methods=['DELETE'])
def delete_address(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM addresses WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return '', 204

# Extra endpoint for gateway: delete by contact_id
@app.route('/addresses/contact/<int:contact_id>', methods=['DELETE'])
def delete_by_contact(contact_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM addresses WHERE contact_id=?", (contact_id,))
    conn.commit()
    conn.close()
    return '', 204

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002)