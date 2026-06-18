from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_FILE = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Access columns by name like a dictionary
    return conn

def init_db():
    """Initializes the database with seed data if it doesn't exist."""
    if not os.path.exists(DB_FILE):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create table with is_available as a boolean integer (0 or 1)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                is_available INTEGER NOT NULL DEFAULT 1
            )
        ''')
        
        # Insert mock data based on the prompt's image
        mock_members = [
            ("Alex Rivers", "Senior Developer", 1),
            ("Samantha Chen", "UX Designer", 0),
            ("Jordan Taylor", "Project Manager", 1),
            ("Maria Garcia", "Marketing Lead", 0)
        ]
        cursor.executemany(
            'INSERT INTO team_members (name, role, is_available) VALUES (?, ?, ?)', 
            mock_members
        )
        conn.commit()
        conn.close()

@app.route('/')
def index():
    """Fetches all team members and displays the dashboard."""
    conn = get_db_connection()
    members = conn.execute('SELECT * FROM team_members').fetchall()
    conn.close()
    return render_template('index.html', members=members)

@app.route('/update_status', methods=['POST'])
def update_status():
    """API endpoint to handle the toggle state synchronization."""
    data = request.get_json()
    member_id = data.get('id')
    # Convert incoming boolean to 1 or 0 for SQLite
    is_available = 1 if data.get('is_available') else 0
    
    try:
        conn = get_db_connection()
        conn.execute(
            'UPDATE team_members SET is_available = ? WHERE id = ?',
            (is_available, member_id)
        )
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "State synchronized successfully"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)