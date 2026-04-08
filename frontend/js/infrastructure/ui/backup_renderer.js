import { escapeHtml } from '../utils.js';

const container = document.getElementById('backups');

export function renderBackups(backups, { onPlay }) {
  container.innerHTML = '';

  if (!backups.length) {
    container.innerText = 'No hay backups';
    return;
  }

  backups.forEach(b => {
    const div = document.createElement('div');
    div.className = 'song';
    div.innerHTML = `
      <div class="art">⌁</div>
      <div class="meta">
        <div class="title">[B${b.id}] ${escapeHtml(b.title)}</div>
        <div class="artist">por ${escapeHtml(b.backedUpBy)} — ${escapeHtml(b.backedUpAt)}</div>
      </div>
      <div class="controls">
        <button class="playbtn">Play</button>
      </div>`;

    div.querySelector('.playbtn').addEventListener('click', () => onPlay(b));
    container.appendChild(div);
  });
}

export function renderBackupsError() {
  container.innerText = 'Error cargando backups';
}