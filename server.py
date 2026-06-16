from flask import Flask, request, jsonify
from flask_cors import CORS
import app as db

server = Flask(__name__)
CORS(server) 

@server.route('/api/next-word', methods=['GET'])
def next_word():
    grade = request.args.get('grade', type=int)
    if not grade:
        return jsonify({"error": "Missing grade parameter"}), 400
        
    word_data = db.get_random_word(grade)
    if word_data:
        return jsonify(word_data)
    else:
        return jsonify({"error": f"No words left for Grade {grade}!"}), 404

@server.route('/api/reset', methods=['POST'])
def reset_pool():
    db.reset_game_pool()
    return jsonify({"status": "success", "message": "Word pool reset successful"})

if __name__ == '__main__':
    db.init_database()
    # Running on 0.0.0.0 makes the server accessible to other devices on your Wi-Fi
    server.run(host='0.0.0.0', port=5000, debug=True)
    
# Add these routes inside your server.py file

@server.route('/api/participants', methods=['GET'])
def list_participants():
    data = db.get_participants()
    return jsonify(data)

@server.route('/api/participants', methods=['POST'])
def create_participant():
    data = request.json
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    grade = data.get('grade')
    
    if not first_name or not last_name or not grade:
        return jsonify({"error": "Missing registration data"}), 400
        
    db.add_participant(first_name, last_name, int(grade))
    return jsonify({"status": "success", "message": f"Added {first_name} {last_name} successfully!"})   

# Change ONLY the last 3 lines of your server.py file to match this:
if __name__ == '__main__':
    db.init_database()
    # Read the PORT assigned by Render, defaulting to 5000 if running locally
    port = int(os.environ.get("PORT", 5000))
    server.run(host='0.0.0.0', port=port)    