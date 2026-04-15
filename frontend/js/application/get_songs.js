import { Song } from '../domain/entities.js';
import { fetchSongs } from '../infrastructure/api/song_api.js';
import { renderSongs, renderSongsError } from '../infrastructure/ui/song_renderer.js';
import { playSong } from './play_song.js';
import { backupSong } from './backup_song.js';

export async function getSongs() {
  try {
    const data  = await fetchSongs();
    const songs = data.map(d => new Song(d));
    renderSongs(songs, {
      onPlay:   s => playSong(s.id, s.title),
      onBackup: s => backupSong(s.id),
    });
  } catch {
    renderSongsError();
  }
}