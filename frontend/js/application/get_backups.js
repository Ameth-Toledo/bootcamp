import { SongBackup } from '../domain/entities.js';
import { fetchBackups } from '../infrastructure/api/song_api.js';
import { renderBackups, renderBackupsError } from '../infrastructure/ui/backup_renderer.js';
import { playBackup } from './play_song.js';

export async function getBackups() {
  try {
    const data    = await fetchBackups();
    const backups = data.map(d => new SongBackup(d));
    renderBackups(backups, {
      onPlay: b => playBackup(b.id),
    });
  } catch {
    renderBackupsError();
  }
}