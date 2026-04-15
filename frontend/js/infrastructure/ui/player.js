const audio    = document.getElementById('player');
const nowTitle = document.getElementById('now-title');
const nowArtist= document.getElementById('now-artist');
const speedInput = document.getElementById('speed');
const speedVal   = document.getElementById('speedVal');

export function playSong(id, label = '') {
  audio.src = `/play/${id}`;
  _applySpeed();
  nowTitle.innerText  = label || `Reproduciendo #${id}`;
  nowArtist.innerText = '';
  audio.play().catch(e => console.warn('Play error:', e));
}

export function playBackup(id) {
  audio.src = `/play_backup/${id}`;
  _applySpeed();
  nowTitle.innerText  = `Backup #${id}`;
  nowArtist.innerText = '';
  audio.play().catch(e => console.warn('Play backup error:', e));
}

export function setSpeed(value) {
  speedInput.value       = value;
  speedVal.innerText     = parseFloat(value).toFixed(1);
  audio.playbackRate     = parseFloat(value);
}

function _applySpeed() {
  const speed = parseFloat(speedInput.value);
  audio.playbackRate = speed;
  speedVal.innerText = speed.toFixed(1);
}