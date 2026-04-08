export async function fetchSongs() {
  const res = await fetch('/api/songs');
  if (!res.ok) throw new Error('Error cargando canciones');
  return res.json();
}

export async function fetchBackups() {
  const res = await fetch('/api/songs_backup');
  if (!res.ok) throw new Error('Error cargando backups');
  return res.json();
}

export async function postBackup(songId) {
  const form = new FormData();
  form.append('backed_by', 'web-ui');
  form.append('note', 'manual backup from UI');
  const res = await fetch(`/api/backup/${songId}`, { method: 'POST', body: form });
  if (!res.ok) throw new Error('Error creando backup');
  return res.json();
}