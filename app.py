from flask import Flask, jsonify, Response, send_from_directory, request, abort
import mysql.connector
import os
import time
import bcrypt

app = Flask(__name__, static_folder='.', static_url_path='')


DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASS'),
    'database': os.getenv('DB_NAME')
}

def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/songs')
def api_songs():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.title, a.name as artist 
        FROM songs s
        INNER JOIN artists a ON s.artist_id = a.id
        ORDER BY s.id
    """)
    rows = cur.fetchall()
    result = []
    for r in rows:
        result.append({'id': r[0], 'title': r[1], 'artist': r[2]})
    cur.close()
    conn.close()
    return jsonify(result)

@app.route('/api/songs_backup')
def api_songs_backup():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT sb.id, sb.original_song_id, sb.title, a.name as artist, 
               sb.backup_note, sb.backed_up_by, sb.backed_up_at 
        FROM songs_backup sb
        INNER JOIN artists a ON sb.artist_id = a.id
        ORDER BY sb.backed_up_at DESC
    """)
    rows = cur.fetchall()
    out = []
    for r in rows:
        out.append({
            'id': r[0],
            'original_song_id': r[1],
            'title': r[2],
            'artist': r[3],
            'backup_note': r[4],
            'backed_up_by': r[5],
            'backed_up_at': r[6].isoformat() if hasattr(r[6], 'isoformat') else r[6]
        })
    cur.close()
    conn.close()
    return jsonify(out)

@app.route('/api/backup/<int:song_id>', methods=['POST'])
def api_backup_song(song_id):
    backed_by = request.form.get('backed_by', 'web-ui')
    note = request.form.get('note', 'manual backup')
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, artist_id, mp3_data FROM songs WHERE id = %s", (song_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return jsonify({'ok': False, 'error': 'song not found'}), 404
    original_id, title, artist_id, mp3_blob = row[0], row[1], row[2], row[3]
    try:
        mp3_bytes = bytes(mp3_blob)
    except Exception:
        mp3_bytes = mp3_blob
    insert_q = ("INSERT INTO songs_backup (original_song_id, title, artist_id, mp3_data, backup_note, backed_up_by, backed_up_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, NOW())")
    cur.execute(insert_q, (original_id, title, artist_id, mp3_bytes, note, backed_by))
    conn.commit()
    backup_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({'ok': True, 'backup_id': backup_id})

@app.route('/play/<id>')
def play_song(id):
    conn = get_db()
    cur = conn.cursor()
    query = "SELECT * FROM songs WHERE id = %s"
    cur.execute(query, (id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        abort(404)
    mp3_blob = row[3]
    try:
        data = bytes(mp3_blob)
    except Exception:
        data = mp3_blob
    cur.close()
    conn.close()
    return Response(data, mimetype='audio/mpeg',
                    headers={"Content-Disposition": "inline; filename=\"%s.mp3\"" % row[1]})

@app.route('/play_backup/<int:backup_id>')
def play_backup(backup_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, artist_id, mp3_data FROM songs_backup WHERE id = %s", (backup_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        abort(404)
    try:
        data = bytes(row[3])
    except Exception:
        data = row[3]
    cur.close()
    conn.close()
    return Response(data, mimetype='audio/mpeg',
                    headers={"Content-Disposition": "inline; filename=\"%s_backup.mp3\"" % row[1]})



@app.route('/api/login', methods=['POST'])
def api_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    if not username or not password:
        return jsonify({'ok': False, 'error': 'missing credentials'}), 400
    
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, username, user_type, password FROM users WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        if row:
            # Verify password using bcrypt
            stored_hash = row[3].encode('utf-8')
            password_bytes = password.encode('utf-8')
            if bcrypt.checkpw(password_bytes, stored_hash):
                return jsonify({'ok': True, 'user_type': row[2] or 'guest', 'username': row[1]})
        return jsonify({'ok': False, 'error': 'invalid credentials'}), 401
    except Exception as e:
        cur.close()
        conn.close()
        return jsonify({'ok': False, 'error': 'authentication error'}), 500


@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, password FROM users WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if row:
            # Verify password using bcrypt
            stored_hash = row[1].encode('utf-8')
            password_bytes = password.encode('utf-8')
            if bcrypt.checkpw(password_bytes, stored_hash):
                return jsonify({'ok': True, 'username': username})
        return jsonify({'ok': False}), 401
    except Exception as e:
        cur.close()
        conn.close()
        return jsonify({'ok': False}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)