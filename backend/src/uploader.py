import sys
sys.path.insert(0, 'src')

from backend.src.infrastructure.db.mysql_song_repository import MySQLSongRepository
from backend.src.infrastructure.db.mysql_artist_repository import MySQLArtistRepository
from backend.src.application.use_cases.upload_songs import UploadSongsUseCase

UPLOAD_DIR = 'uploads'

if __name__ == '__main__':
    use_case = UploadSongsUseCase(MySQLSongRepository(), MySQLArtistRepository())
    results = use_case.execute(UPLOAD_DIR)

    success = [r for r in results if r.success]
    skipped = [r for r in results if r.skipped]
    errors   = [r for r in results if not r.success and not r.skipped]

    for r in results:
        if r.success:
            print(f"✓ {r.filename} → ID {r.song_id}")
        elif r.skipped:
            print(f"↷ {r.filename} (ya existe, saltado)")
        else:
            print(f"✗ {r.filename}: {r.error}")

    print(f"\nExitosos: {len(success)} | Saltados: {len(skipped)} | Errores: {len(errors)}")