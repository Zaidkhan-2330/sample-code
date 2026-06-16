from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app)

NOTES_FILE = 'notes.json'

def load_notes():
    """Load notes from JSON file"""
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, 'r') as f:
            return json.load(f)
    return []

def save_notes(notes):
    """Save notes to JSON file"""
    with open(NOTES_FILE, 'w') as f:
        json.dump(notes, f, indent=2)

def get_next_id(notes):
    """Get next available ID"""
    if not notes:
        return 1
    return max(note['id'] for note in notes) + 1

@app.route('/api/notes', methods=['POST'])
def create_note():
    try:
        data = request.get_json()
        
        if not data.get('title') or not data.get('content'):
            return jsonify({'error': 'Title and content are required'}), 400
        
        notes = load_notes()
        
        new_note = {
            'id': get_next_id(notes),
            'title': data['title'],
            'content': data['content'],
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        notes.append(new_note)
        save_notes(notes)
        
        return jsonify(new_note), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes', methods=['GET'])
def get_notes():
    try:
        notes = load_notes()
        notes.sort(key=lambda x: x['created_at'], reverse=True)
        return jsonify(notes), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    try:
        notes = load_notes()
        note = next((n for n in notes if n['id'] == note_id), None)
        
        if note:
            return jsonify(note), 200
        return jsonify({'error': 'Note not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    try:
        data = request.get_json()
        notes = load_notes()
        
        note = next((n for n in notes if n['id'] == note_id), None)
        
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        if 'title' in data:
            note['title'] = data['title']
        if 'content' in data:
            note['content'] = data['content']
        
        note['updated_at'] = datetime.now().isoformat()
        
        save_notes(notes)
        return jsonify(note), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    try:
        notes = load_notes()
        note = next((n for n in notes if n['id'] == note_id), None)
        
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        notes = [n for n in notes if n['id'] != note_id]
        save_notes(notes)
        
        return jsonify({'message': 'Note deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    print("Starting Notes App Backend...")
    print("Server running on http://localhost:5000")
    app.run(debug=True, port=5000)