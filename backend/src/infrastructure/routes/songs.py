from flask import Blueprint, jsonify, request

from backend.src.application.use_cases.get_songs import GetSongsUseCase, GetSongsBackupUseCase
from backend.src.application.use_cases.backup_song import BackupSongUseCase
from backend.src.infrastructure.db.mysql_song_repository import MySQLSongRepository, MySQLSongBackupRepository

songs_bp = Blueprint('songs', __name__)

_song_repo = MySQLSongRepository()
_backup_repo = MySQLSongBackupRepository()


@songs_bp.route('/api/songs')
def list_songs():
    songs = GetSongsUseCase(_song_repo).execute()
    return jsonify([{'id': s.id, 'title': s.title, 'artist': s.artist_id} for s in songs])


@songs_bp.route('/api/songs_backup')
def list_songs_backup():
    backups = GetSongsBackupUseCase(_backup_repo).execute()
    return jsonify([
        {
            'id': b.id,
            'original_song_id': b.original_song_id,
            'title': b.title,
            'artist': b.artist_id,
            'backup_note': b.backup_note,
            'backed_up_by': b.backed_up_by,
            'backed_up_at': b.backed_up_at.isoformat() if b.backed_up_at else None,
        }
        for b in backups
    ])


@songs_bp.route('/api/backup/<int:song_id>', methods=['POST'])
def backup_song(song_id):
    backed_by = request.form.get('backed_by', 'web-ui')
    note = request.form.get('note', 'manual backup')
    try:
        backup_id = BackupSongUseCase(_song_repo, _backup_repo).execute(song_id, backed_by, note)
        return jsonify({'ok': True, 'backup_id': backup_id})
    except ValueError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404