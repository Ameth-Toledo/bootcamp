from flask import Blueprint, jsonify, request

from backend.src.application.use_cases.playlist_use_cases import (
    AddSongToPlaylistUseCase,
    CreatePlaylistUseCase,
    DeletePlaylistUseCase,
    GetPlaylistSongsUseCase,
    GetPlaylistsUseCase,
    RemoveSongFromPlaylistUseCase,
)
from backend.src.infrastructure.db.mysql_playlist_repository import MySQLPlaylistRepository

playlists_bp = Blueprint('playlists', __name__)

_repo = MySQLPlaylistRepository()


@playlists_bp.route('/api/playlists', methods=['GET'])
def get_playlists():
    playlists = GetPlaylistsUseCase(_repo).execute()
    return jsonify([
        {
            'id': p.id,
            'name': p.name,
            'created_by': p.created_by,
            'created_at': p.created_at.isoformat() if p.created_at else None,
        }
        for p in playlists
    ])


@playlists_bp.route('/api/playlists', methods=['POST'])
def create_playlist():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    created_by = (data.get('created_by') or 'guest').strip()
    try:
        pl_id = CreatePlaylistUseCase(_repo).execute(name, created_by)
        return jsonify({'ok': True, 'id': pl_id}), 201
    except ValueError as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@playlists_bp.route('/api/playlists/<int:pl_id>', methods=['DELETE'])
def delete_playlist(pl_id):
    DeletePlaylistUseCase(_repo).execute(pl_id)
    return jsonify({'ok': True})


@playlists_bp.route('/api/playlists/<int:pl_id>/songs', methods=['GET'])
def get_playlist_songs(pl_id):
    songs = GetPlaylistSongsUseCase(_repo).execute(pl_id)
    return jsonify([
        {'position': s.position, 'playlist_id': s.playlist_id, 'song_id': s.song_id}
        for s in songs
    ])


@playlists_bp.route('/api/playlists/<int:pl_id>/songs', methods=['POST'])
def add_song_to_playlist(pl_id):
    data = request.get_json(silent=True) or {}
    song_id = data.get('song_id')
    if not song_id:
        return jsonify({'ok': False, 'error': 'song_id is required'}), 400
    try:
        position = AddSongToPlaylistUseCase(_repo).execute(pl_id, int(song_id))
        return jsonify({'ok': True, 'position': position}), 201
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@playlists_bp.route('/api/playlists/<int:pl_id>/songs/<int:song_id>', methods=['DELETE'])
def remove_song_from_playlist(pl_id, song_id):
    RemoveSongFromPlaylistUseCase(_repo).execute(pl_id, song_id)
    return jsonify({'ok': True})
