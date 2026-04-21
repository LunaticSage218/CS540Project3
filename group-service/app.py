import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "/data/groups.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS groups
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS group_members
                 (group_id INTEGER,
                  contact_id INTEGER,
                  PRIMARY KEY (group_id, contact_id))''')
    conn.commit()
    conn.close()

@app.route('/groups', methods=['GET'])
def get_groups():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name FROM groups")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"id": r[0], "name": r[1]} for r in rows])

@app.route('/groups/<int:group_id>/contacts', methods=['GET'])
def get_group_contacts(group_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT contact_id FROM group_members WHERE group_id=?", (group_id,))
    rows = c.fetchall()
    conn.close()
    return jsonify([r[0] for r in rows])

@app.route('/groups/<int:group_id>/contacts', methods=['POST'])
def add_contact_to_group(group_id):
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO group_members (group_id, contact_id) VALUES (?, ?)",
              (group_id, data['contact_id']))
    conn.commit()
    conn.close()
    return '', 201

@app.route('/groups/<int:group_id>/contacts/<int:contact_id>', methods=['DELETE'])
def remove_contact_from_group(group_id, contact_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM group_members WHERE group_id=? AND contact_id=?", (group_id, contact_id))
    conn.commit()
    conn.close()
    return '', 204

# Cleanup when contact is deleted
@app.route('/contacts/<int:contact_id>/memberships', methods=['DELETE'])
def delete_memberships(contact_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM group_members WHERE contact_id=?", (contact_id,))
    conn.commit()
    conn.close()
    return '', 204

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5003)