import { postBackup } from '../infrastructure/api/song_api.js';
import { getBackups } from './get_backups.js';

export async function backupSong(songId) {
  try {
    const result = await postBackup(songId);
    if (result.ok) {
      alert(`Backup creado: #${result.backup_id}`);
      getBackups();
    } else {
      alert(`Error en backup: ${result.error || 'desconocido'}`);
    }
  } catch {
    alert('Error al crear backup');
  }
}