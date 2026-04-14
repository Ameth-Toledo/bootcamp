from flask import Flask, jsonify, Response, request, abort, render_template, make_response
import mysql.connector
import os
import time
import bcrypt  
app = Flask(__name__, static_folder='.', static_url_path='')

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASS'),
    'database': os.getenv('DB_NAME'),
}


def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/songs')
def api_songs():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, artist_id FROM songs")
    rows = cur.fetchall()
    result = []
    for r in rows:
        result.append({'id': r[0], 'title': r[1], 'artist_id': r[2]})
    cur.close()
    conn.close()
    return jsonify(result)


@app.route('/api/songs_backup')
def api_songs_backup():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, original_song_id, title, artist_id, backup_note, backed_up_by, backed_up_at FROM songs_backup ORDER BY backed_up_at DESC")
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
    # Crear una copia en songs_backup de la canción indicada
    backed_by = request.form.get('backed_by', 'web-ui')
    note = request.form.get('note', 'manual backup')
    conn = get_db()
    cur = conn.cursor()
    # Obtener la canción original
    cur.execute(
        "SELECT id, title, artist_id, mp3_data FROM songs WHERE id = %s", (song_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return jsonify({'ok': False, 'error': 'song not found'}), 404
    original_id, title, artist, mp3_blob = row[0], row[1], row[2], row[3]
    try:
        mp3_bytes = bytes(mp3_blob)
    except Exception:
        mp3_bytes = mp3_blob
    # Insertar en songs_backup
    insert_q = ("INSERT INTO songs_backup (original_song_id, title, artist, mp3_data, backup_note, backed_up_by, backed_up_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, NOW())")
    cur.execute(insert_q, (original_id, title,
                artist, mp3_bytes, note, backed_by))
    conn.commit()
    backup_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({'ok': True, 'backup_id': backup_id})


@app.route('/play/<int:song_id>')
def play_song(song_id):
    t_start = time.perf_counter()
    conn = get_db()
    cur = conn.cursor()
    # Parameterised query — no string concatenation; prevents SQL injection
    cur.execute("SELECT id, title, mp3_data FROM songs WHERE id = %s", (song_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        abort(404)
    try:
        data = bytes(row[2])
    except Exception:
        data = row[2]
    cur.close()
    conn.close()

    elapsed = time.perf_counter() - t_start

    resp = make_response(data)
    resp.headers['Content-Type'] = 'audio/mpeg'
    resp.headers['Content-Disposition'] = f'inline; filename="{row[1]}.mp3"'
    resp.headers['Content-Length'] = len(data)
    # Allow clients to cache the audio for 1 hour — avoids redundant DB round-trips
    resp.headers['Cache-Control'] = 'public, max-age=3600'
    resp.headers['X-Delivery-Time-Ms'] = f'{elapsed * 1000:.2f}'
    return resp


@app.route('/play_backup/<int:backup_id>')
def play_backup(backup_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title, artist, mp3_data FROM songs_backup WHERE id = %s", (backup_id,))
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
                    headers={"Content-Disposition": f'inline; filename="{row[1]}_backup.mp3"'})


# ---------------------------------------------------------------------------
# Playlist routes
# ---------------------------------------------------------------------------

@app.route('/api/playlists', methods=['GET'])
def api_get_playlists():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, created_by, created_at FROM playlists ORDER BY created_at DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{
        'id': r[0],
        'name': r[1],
        'created_by': r[2],
        'created_at': r[3].isoformat() if hasattr(r[3], 'isoformat') else r[3],
    } for r in rows])


@app.route('/api/playlists', methods=['POST'])
def api_create_playlist():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    created_by = (data.get('created_by') or 'guest').strip()
    if not name:
        return jsonify({'ok': False, 'error': 'name is required'}), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO playlists (name, created_by, created_at) VALUES (%s, %s, NOW())",
        (name, created_by),
    )
    conn.commit()
    pl_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({'ok': True, 'id': pl_id}), 201


@app.route('/api/playlists/<int:pl_id>', methods=['DELETE'])
def api_delete_playlist(pl_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM playlists WHERE id = %s", (pl_id,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'ok': True})


@app.route('/api/playlists/<int:pl_id>/songs', methods=['GET'])
def api_get_playlist_songs(pl_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT ps.position, s.id, s.title, s.artist_id "
        "FROM playlist_songs ps JOIN songs s ON ps.song_id = s.id "
        "WHERE ps.playlist_id = %s ORDER BY ps.position",
        (pl_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([
        {'position': r[0], 'id': r[1], 'title': r[2], 'artist_id': r[3]}
        for r in rows
    ])


@app.route('/api/playlists/<int:pl_id>/songs', methods=['POST'])
def api_add_song_to_playlist(pl_id):
    data = request.get_json(silent=True) or {}
    song_id = data.get('song_id')
    if not song_id:
        return jsonify({'ok': False, 'error': 'song_id is required'}), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT COALESCE(MAX(position), 0) FROM playlist_songs WHERE playlist_id = %s",
        (pl_id,),
    )
    next_pos = cur.fetchone()[0] + 1
    cur.execute(
        "INSERT INTO playlist_songs (playlist_id, song_id, position) VALUES (%s, %s, %s)",
        (pl_id, song_id, next_pos),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'ok': True, 'position': next_pos}), 201


@app.route('/api/playlists/<int:pl_id>/songs/<int:song_id>', methods=['DELETE'])
def api_remove_song_from_playlist(pl_id, song_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM playlist_songs WHERE playlist_id = %s AND song_id = %s",
        (pl_id, song_id),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'ok': True})


@app.route('/api/login', methods=['POST'])
def api_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    if not username or not password:
        return jsonify({'ok': False, 'error': 'missing credentials'}), 400

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, username, user_type, password FROM users WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row:
            # Comparación directa de texto plano
            stored_password = row[3]
            if password == stored_password:
                return jsonify({'ok': True, 'user_type': row[2] or 'guest', 'username': row[1]})
        return jsonify({'ok': False, 'error': 'invalid credentials'}), 401
    except Exception as e:
        cur.close()
        conn.close()
        return jsonify({'ok': False, 'error': 'authentication error'}), 500


@app.route('/login', methods=['POST'])
def login():
    _json = request.get_json(silent=True) or {}
    username = (request.form.get('username') or _json.get('u') or _json.get('username') or '').strip()
    password = (request.form.get('password') or _json.get('p') or _json.get('password') or '').strip()
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, password FROM users WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if row:
            # Comparación directa de texto plano
            stored_password = row[1]
            if password == stored_password:
                return jsonify({'ok': True, 'username': username})
        return jsonify({'ok': False}), 401
    except Exception as e:
        cur.close()
        conn.close()
        return jsonify({'ok': False}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
