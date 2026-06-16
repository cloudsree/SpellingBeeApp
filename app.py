import os
import random
import psycopg2
from psycopg2.extras import RealDictCursor

# The cloud host will automatically provide this environment variable
DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/spelling_bee')

def get_db_connection():
    """Establishes a connection to the cloud PostgreSQL database."""
    return psycopg2.connect(DATABASE_URL)

def init_database():
    """Creates the tables in PostgreSQL and inserts initial words."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Words Table Setup
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS words (
            id SERIAL PRIMARY KEY,
            word TEXT NOT NULL,
            grade INTEGER NOT NULL,
            definition TEXT,
            sentence TEXT,
            is_used INTEGER DEFAULT 0
        )
    ''')
    
    # 2. Participants Table Setup
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS participants (
            id SERIAL PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            grade INTEGER NOT NULL,
            status TEXT DEFAULT 'Active'
        )
    ''')
    
    # 3. Insert sample words if empty
    cursor.execute("SELECT COUNT(*) FROM words;")
    if cursor.fetchone()[0] == 0:
        sample_words = [
            ("blanket", 3, "A large piece of bed covering.", "She pulled the blanket up."),
            ("mischievous", 5, "Fond of causing trouble.", "The mischievous puppy chewed the slipper."),
            ("unanimous", 8, "Fully in agreement.", "The jury reached a unanimous verdict."),
            ("cacophony", 10, "A harsh mixture of sounds.", "A cacophony of car horns woke us up.")
        ]
        cursor.executemany('''
            INSERT INTO words (word, grade, definition, sentence) 
            VALUES (%s, %s, %s, %s)
        ''', sample_words)
        
    conn.commit()
    cursor.close()
    conn.close()

def get_random_word(grade):
    conn = get_db_connection()
    # RealDictCursor allows us to fetch rows as clean Python dictionaries
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    cursor.execute('SELECT id, word, definition, sentence FROM words WHERE grade = %s AND is_used = 0', (grade,))
    available_words = cursor.fetchall()
    
    if not available_words:
        cursor.close()
        conn.close()
        return None
        
    chosen_word = random.choice(available_words)
    
    # Update flag
    cursor.execute('UPDATE words SET is_used = 1 WHERE id = %s', (chosen_word['id'],))
    conn.commit()
    cursor.close()
    conn.close()
    
    return chosen_word

def add_participant(first_name, last_name, grade):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO participants (first_name, last_name, grade)
        VALUES (%s, %s, %s)
    ''', (first_name, last_name, grade))
    conn.commit()
    cursor.close()
    conn.close()

def get_participants():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT id, first_name, last_name, grade, status FROM participants ORDER BY grade ASC, last_name ASC')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def reset_game_pool():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE words SET is_used = 0")
    conn.commit()
    cursor.close()
    conn.close()