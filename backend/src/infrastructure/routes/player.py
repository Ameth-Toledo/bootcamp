from flask import Blueprint, Response, abort

from backend.src.application.use_cases.get_song_audio import GetSongAudioUseCase, GetBackupAudioUseCase
from backend.src.infrastructure.db.mysql_song_repository import MySQLSongRepository, MySQLSongBackupRepository

player_bp = Blueprint('player', __name__)

_song_repo = MySQLSongRepository()
_backup_repo = MySQLSongBackupRepository()


@player_bp.route('/play/<int:song_id>')
def play_song(song_id):
    result = GetSongAudioUseCase(_song_repo).execute(song_id)
    if not result:
        abort(404)
    mp3_data, title = result
    return Response(
        mp3_data,
        mimetype='audio/mpeg',
        headers={"Content-Disposition": f'inline; filename="{title}.mp3"'},
    )


@player_bp.route('/play_backup/<int:backup_id>')
def play_backup(backup_id):
    result = GetBackupAudioUseCase(_backup_repo).execute(backup_id)
    if not result:
        abort(404)
    mp3_data, title = result
    return Response(
        mp3_data,
        mimetype='audio/mpeg',
        headers={"Content-Disposition": f'inline; filename="{title}_backup.mp3"'},
    )