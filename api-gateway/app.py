import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

CORE_URL    = "http://contact-core:5001/contacts"
ADDRESS_URL = "http://address-service:5002/addresses"
GROUP_URL   = "http://group-service:5003"

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    # Fetch core contacts
    resp = requests.get(CORE_URL)
    contacts = resp.json()

    # Enrich with address
    for c in contacts:
        addr_resp = requests.get(ADDRESS_URL, params={'contact_id': c['id']})
        addresses = addr_resp.json()
        c['address'] = addresses[0]['address'] if addresses else ""
        # Optionally fetch groups, but original UI doesn't need them
    return jsonify(contacts)

@app.route('/api/contacts', methods=['POST'])
def create_contact():
    data = request.json
    # 1. Create core contact
    core_payload = {"name": data['name'], "phone": data['phone']}
    resp = requests.post(CORE_URL, json=core_payload)
    contact_id = resp.json()['id']

    # 2. Create address
    addr_payload = {"contact_id": contact_id, "address": data.get('address', '')}
    requests.post(ADDRESS_URL, json=addr_payload)

    return jsonify({"id": contact_id}), 201

@app.route('/api/contacts/<int:id>', methods=['PUT'])
def update_contact(id):
    data = request.json
    # Update core
    core_payload = {"name": data['name'], "phone": data['phone']}
    requests.put(f"{CORE_URL}/{id}", json=core_payload)

    # Update address: find address id first
    addr_resp = requests.get(ADDRESS_URL, params={'contact_id': id})
    addresses = addr_resp.json()
    if addresses:
        addr_id = addresses[0]['id']
        requests.put(f"{ADDRESS_URL}/{addr_id}", json={"address": data['address']})
    else:
        # create if missing
        requests.post(ADDRESS_URL, json={"contact_id": id, "address": data['address']})
    return '', 204

@app.route('/api/contacts/<int:id>', methods=['DELETE'])
def delete_contact(id):
    # Delete core
    requests.delete(f"{CORE_URL}/{id}")
    # Delete address(es)
    requests.delete(f"{ADDRESS_URL}/contact/{id}")
    # Delete group memberships
    requests.delete(f"{GROUP_URL}/contacts/{id}/memberships")
    return '', 204

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)