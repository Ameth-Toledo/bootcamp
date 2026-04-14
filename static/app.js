let user_type = 'guest';
let currentUsername = 'guest';

// ---- Playlist state ----
let playlists = [];
let activeSongList = []; // [{id, title}] — set when playing a playlist queue
let activeSongIndex = -1;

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
        currentUsername = j.username || 'guest';
        document.getElementById('login-res').innerText = 'Logged as ' + user_type;
        loadBackups();
        loadPlaylists();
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

// ============================================================
// Songs
// ============================================================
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
        <button class="playbtn" onclick="play(${s.id}, '${escapeHtml(s.title)}')">Play</button>
        <button class="backupbtn" onclick="backup(${s.id})">Backup</button>
        <button class="addbtn" onclick="showAddToPlaylist(${s.id})" title="Agregar a playlist">+PL</button>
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

function play(id, title) {
  if (user_type === 'admin') {
    console.log('Admin is playing');
  }
  activeSongList = [];
  activeSongIndex = -1;
  const audio = document.getElementById('player');
  audio.src = '/play/' + id;
  document.getElementById('now-title').innerText = title || ('Reproduciendo #' + id);
  document.getElementById('now-artist').innerText = '';
  const speed = parseFloat(document.getElementById('speedSidebar').value);
  audio.playbackRate = speed;
  syncSpeedDisplay(speed);
  audio.play().catch(e => console.log('Play err', e));
}

function playBackup(id) {
  activeSongList = [];
  activeSongIndex = -1;
  const audio = document.getElementById('player');
  audio.src = '/play_backup/' + id;
  const speed = parseFloat(document.getElementById('speedSidebar').value);
  audio.playbackRate = speed;
  syncSpeedDisplay(speed);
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
  document.getElementById('speedSidebar').value = v;
  document.getElementById('speedPlayer').value = v;
  syncSpeedDisplay(v);
  document.getElementById('player').playbackRate = parseFloat(v);
}

function syncSpeedDisplay(v) {
  const formatted = parseFloat(v).toFixed(1);
  document.getElementById('speedVal').innerText = formatted;
  document.getElementById('speedValPlayer').innerText = formatted;
}

// ============================================================
// Playlists
// ============================================================
function loadPlaylists() {
  fetch('/api/playlists')
    .then(r => r.json())
    .then(list => {
      playlists = list;
      drawPlaylists(list);
    })
    .catch(() => { document.getElementById('playlists').innerText = 'Error cargando playlists'; });
}

function drawPlaylists(list) {
  const container = document.getElementById('playlists');
  container.innerHTML = '';
  if (!list.length) {
    container.innerText = 'No hay playlists aún.';
    return;
  }
  list.forEach(pl => {
    const d = document.createElement('div');
    d.className = 'song';
    d.innerHTML = `
      <div class="art" style="font-size:18px">♫</div>
      <div class="meta">
        <div class="title">${escapeHtml(pl.name)}</div>
        <div class="artist">por ${escapeHtml(pl.created_by)}</div>
      </div>
      <div class="controls">
        <button class="playbtn" onclick="openPlaylistDetail(${pl.id}, '${escapeHtml(pl.name)}')">Ver</button>
        <button class="backupbtn" onclick="deletePlaylist(${pl.id})">✕</button>
      </div>`;
    container.appendChild(d);
  });
}

function showCreatePlaylist() {
  const f = document.getElementById('new-playlist-form');
  f.style.display = f.style.display === 'none' || !f.style.display ? 'flex' : 'none';
}

function hideCreatePlaylist() {
  document.getElementById('new-playlist-form').style.display = 'none';
  document.getElementById('pl-name').value = '';
}

function createPlaylist() {
  const name = document.getElementById('pl-name').value.trim();
  if (!name) { alert('Ingresa un nombre para la playlist'); return; }
  fetch('/api/playlists', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, created_by: currentUsername }),
  })
    .then(r => r.json())
    .then(j => {
      if (j.ok) {
        hideCreatePlaylist();
        loadPlaylists();
      } else {
        alert('Error: ' + (j.error || 'unknown'));
      }
    })
    .catch(() => alert('Error creando playlist'));
}

function deletePlaylist(plId) {
  if (!confirm('¿Eliminar esta playlist?')) return;
  fetch('/api/playlists/' + plId, { method: 'DELETE' })
    .then(() => {
      closePlaylistDetail();
      loadPlaylists();
    })
    .catch(() => alert('Error eliminando playlist'));
}

function openPlaylistDetail(plId, plName) {
  document.getElementById('pl-detail-name').innerText = plName;
  document.getElementById('playlist-detail').dataset.plid = plId;
  document.getElementById('playlist-detail').style.display = 'block';
  loadPlaylistSongs(plId);
}

function closePlaylistDetail() {
  document.getElementById('playlist-detail').style.display = 'none';
  activeSongList = [];
  activeSongIndex = -1;
}

function loadPlaylistSongs(plId) {
  fetch('/api/playlists/' + plId + '/songs')
    .then(r => r.json())
    .then(songs => {
      activeSongList = songs;
      const container = document.getElementById('pl-detail-songs');
      container.innerHTML = '';
      if (!songs.length) {
        container.innerText = 'Playlist vacía — agrega canciones con el botón +PL.';
        return;
      }
      songs.forEach((s, i) => {
        const d = document.createElement('div');
        d.className = 'song';
        d.innerHTML = `
          <div class="art" style="font-size:13px;width:24px">${s.position}</div>
          <div class="meta">
            <div class="title">${escapeHtml(s.title)}</div>
          </div>
          <div class="controls">
            <button class="playbtn" onclick="playPlaylistAt(${i})">▶</button>
            <button class="backupbtn" onclick="removeFromPlaylist(${plId}, ${s.id})">✕</button>
          </div>`;
        container.appendChild(d);
      });
    })
    .catch(() => { document.getElementById('pl-detail-songs').innerText = 'Error cargando'; });
}

function playPlaylist() {
  if (!activeSongList.length) return;
  playPlaylistAt(0);
}

function playPlaylistAt(index) {
  if (index < 0 || index >= activeSongList.length) return;
  activeSongIndex = index;
  const s = activeSongList[index];
  const audio = document.getElementById('player');
  audio.src = '/play/' + s.id;
  document.getElementById('now-title').innerText = s.title;
  document.getElementById('now-artist').innerText = `Playlist · ${index + 1}/${activeSongList.length}`;
  const speed = parseFloat(document.getElementById('speedSidebar').value);
  audio.playbackRate = speed;
  syncSpeedDisplay(speed);
  audio.play().catch(e => console.log('Playlist play err', e));
}

// Auto-advance to next track when current ends
document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('player').addEventListener('ended', () => {
    if (activeSongIndex >= 0 && activeSongIndex < activeSongList.length - 1) {
      playPlaylistAt(activeSongIndex + 1);
    } else {
      activeSongIndex = -1;
      document.getElementById('now-title').innerText = 'Playlist terminada';
    }
  });
});

function removeFromPlaylist(plId, songId) {
  fetch('/api/playlists/' + plId + '/songs/' + songId, { method: 'DELETE' })
    .then(() => loadPlaylistSongs(plId))
    .catch(() => alert('Error eliminando canción de la playlist'));
}

function showAddToPlaylist(songId) {
  if (!playlists.length) {
    alert('Crea una playlist primero.');
    return;
  }
  const opts = playlists.map((pl, i) => `${i + 1}. ${pl.name}`).join('\n');
  const choice = prompt(`Elige una playlist (número):\n${opts}`);
  const idx = parseInt(choice, 10) - 1;
  if (isNaN(idx) || idx < 0 || idx >= playlists.length) return;
  const plId = playlists[idx].id;
  fetch('/api/playlists/' + plId + '/songs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ song_id: songId }),
  })
    .then(r => r.json())
    .then(j => {
      if (j.ok) {
        alert('Canción agregada a la playlist.');
        // Refresh detail if open
        const detail = document.getElementById('playlist-detail');
        if (detail.style.display !== 'none' && parseInt(detail.dataset.plid) === plId) {
          loadPlaylistSongs(plId);
        }
      } else {
        alert('Error: ' + (j.error || 'unknown'));
      }
    })
    .catch(() => alert('Error agregando canción'));
}

// util escape básico para evitar inyección de HTML en la UI
function escapeHtml(str) {
  if (!str && str !== 0) return '';
  return String(str).replace(/[&<>"'`=\/]/g, function(s) {
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;','/':'&#x2F;','`':'&#x60;','=':'&#x3D;'}[s];
  });
}

// carga inicial
loadSongs();
loadBackups();
loadPlaylists();

