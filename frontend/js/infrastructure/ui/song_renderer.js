import { escapeHtml } from '../utils.js';

const container = document.getElementById('songs');

export function renderSongs(songs, { onPlay, onBackup }) {
  container.innerHTML = '';

  if (!songs.length) {
    container.innerText = 'No hay canciones disponibles';
    return;
  }

  songs.forEach(s => {
    const div = document.createElement('div');
    div.className = 'song';
    div.innerHTML = `
      <div class="art">♪</div>
      <div class="meta">
        <div class="title">${escapeHtml(s.title)}</div>
        <div class="artist">${escapeHtml(s.artist)}</div>
      </div>
      <div class="controls">
        <button class="playbtn">Play</button>
        <button class="backupbtn">Backup</button>
      </div>`;

    div.querySelector('.playbtn').addEventListener('click', () => onPlay(s));
    div.querySelector('.backupbtn').addEventListener('click', () => onBackup(s));
    container.appendChild(div);
  });
}

export function renderSongsError() {
  container.innerText = 'Error cargando canciones';
}