import { getSongs }   from './application/get_songs.js';
import { getBackups } from './application/get_backups.js';
import { setSpeed }   from './infrastructure/ui/player.js';

getSongs();
getBackups();

document.getElementById('speed').addEventListener('input', e => setSpeed(e.target.value));