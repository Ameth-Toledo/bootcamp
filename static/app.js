let user_type = 'guest';

function doLogin() {
  const u = document.getElementById('u').value;
  const p = document.getElementById('p').value;
  const form = new FormData();
  form.append('username', u);
  form.append('password', p);
  
  fetch('/api/login', { method: 'POST', body: form })
    .then(r => r.json())
    .then(j => {
      if (j.ok) {
        user_type = j.user_type || 'guest';
        document.getElementById('login-res').innerText = 'Logged as ' + user_type;
        loadBackups();
      } else {
        document.getElementById('login-res').innerText = 'Login failed: ' + (j.error || 'invalid credentials');
      }
    })
    .catch(e => {
      console.error('Login error:', e);
      document.getElementById('login-res').innerText = 'Login error';
    });
}

function loadSongs() {
  fetch('/api/songs')
    .then(r => r.json())
    .then(drawSongs)
    .catch(e => { document.getElementById('songs').innerText = 'Error cargando'; });
}

function loadBackups() {
  fetch('/api/songs_backup')
    .then(r => r.json())
    .then(drawBackups)
    .catch(e => { document.getElementById('backups').innerText = 'Error cargando backups'; });
}

function drawSongs(list) {
  const container = document.getElementById('songs');
  container.innerHTML = '';
  list.forEach(s => {
    const d = document.createElement('div');
    d.className = 'song';
    d.innerHTML = `
      <div class="art">♪</div>
      <div class="meta">
        <div class="title">${escapeHtml(s.title)}</div>
        <div class="artist">${escapeHtml(s.artist)}</div>
      </div>
      <div class="controls">
        <button class="playbtn" onclick="play(${s.id})">Play</button>
        <button class="backupbtn" onclick="backup(${s.id})">Backup</button>
      </div>`;
    container.appendChild(d);
  });
}

function drawBackups(list) {
  const container = document.getElementById('backups');
  container.innerHTML = '';
  if (!list.length) {
    container.innerText = 'No backups';
    return;
  }
  list.forEach(b => {
    const d = document.createElement('div');
    d.className = 'song';
    d.innerHTML = `
      <div class="art">⌁</div>
      <div class="meta">
        <div class="title">[B${b.id}] ${escapeHtml(b.title)}</div>
        <div class="artist">by ${escapeHtml(b.backed_up_by)} at ${escapeHtml(b.backed_up_at)}</div>
      </div>
      <div class="controls">
        <button class="playbtn" onclick="playBackup(${b.id})">Play</button>
      </div>`;
    container.appendChild(d);
  });
}

function play(id) {
  if (user_type == 'admin') {
    console.log('Admin is playing');
  }
  const audio = document.getElementById('player');
  audio.src = '/play/' + id;
  // actualizar info sencilla
  document.getElementById('now-title').innerText = 'Reproduciendo #' + id;
  document.getElementById('now-artist').innerText = '';
  // aplicar velocidad actual
  const speed = parseFloat(document.getElementById('speedSidebar').value);
  audio.playbackRate = speed;
  const formatted = speed.toFixed(1);
  document.getElementById('speedVal').innerText = formatted;
  document.getElementById('speedValPlayer').innerText = formatted;
  audio.play().catch(e => console.log('Play err', e));
}

function playBackup(id) {
  const audio = document.getElementById('player');
  audio.src = '/play_backup/' + id;
  const speed = parseFloat(document.getElementById('speedSidebar').value);
  audio.playbackRate = speed;
  const formatted = speed.toFixed(1);
  document.getElementById('speedVal').innerText = formatted;
  document.getElementById('speedValPlayer').innerText = formatted;
  document.getElementById('now-title').innerText = 'Backup #' + id;
  document.getElementById('now-artist').innerText = '';
  audio.play().catch(e => console.log('Play backup err', e));
}

function backup(id) {
  const form = new FormData();
  form.append('backed_by', user_type);
  form.append('note', 'manual backup from UI');
  fetch('/api/backup/' + id, { method: 'POST', body: form })
    .then(r => r.json())
    .then(j => {
      if (j.ok) {
        alert('Backup created: ' + j.backup_id);
        loadBackups();
      } else {
        alert('Backup failed: ' + (j.error || 'unknown'));
      }
    })
    .catch(e => alert('Backup error'));
}

function setSpeed(v) {
  // sincronizar ambos controles de velocidad con IDs únicos
  const speedSidebar = document.getElementById('speedSidebar');
  const speedPlayer = document.getElementById('speedPlayer');
  speedSidebar.value = v;
  speedPlayer.value = v;
  const formatted = parseFloat(v).toFixed(1);
  document.getElementById('speedVal').innerText = formatted;
  document.getElementById('speedValPlayer').innerText = formatted;
  const audio = document.getElementById('player');
  audio.playbackRate = parseFloat(v);
}

// util escape básico para evitar inyección de HTML en la UI
function escapeHtml(str){
  if (!str && str !== 0) return '';
  return String(str).replace(/[&<>"'`=\/]/g, function(s) {
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;','/':'&#x2F;','`':'&#x60;','=':'&#x3D;'}[s];
  });
}

// carga inicial
loadSongs();
loadBackups();
