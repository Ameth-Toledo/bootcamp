-- =========================================
-- DATABASE
-- =========================================
DROP DATABASE IF EXISTS broken_tunes;
CREATE DATABASE broken_tunes;
USE broken_tunes;

-- =========================================
-- USERS
-- =========================================
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(100) NOT NULL UNIQUE,
  password CHAR(60) NOT NULL,
  user_type VARCHAR(50) NOT NULL DEFAULT 'user'
);

INSERT INTO users (username, password, user_type) VALUES
('admin', '1234', 'admin'),
('user',  '1234', 'user');

-- =========================================
-- ARTISTS
-- =========================================
CREATE TABLE artists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL UNIQUE
);

INSERT INTO artists (name) VALUES
('broken band'), ('lazy artist'), ('neon roads'), ('minimalista'),
('lofi beats'), ('clip band'), ('drift'), ('loopers'),
('encoderz'), ('echoes'), ('dj test'), ('factory'),
('strange/artist<>'), ('soloist'), ('twin'), ('oldies'),
('various'), ('stageband'), ('artist a & artist b'), ('composer'),
('finale'), ('prelude'), ('shorts'), ('sampler'),
('testlab'), ('studio'), ('editor'), ('field'),
('qa'), ('beta'), ('verbose artist'), ('punctuated'),
('brackets'), ('slasher'), ('csv band'), ('whitespace'),
('WeirdSpacing'), ('icons'), ('dupers'), ('noise'),
('glitchers'), ('numbers'), ('underscore'), ('artistlower'),
('artistup'), ('artistmix'), ('spacing'), ('trim'),
('longartistname_whichisalsoquitelongtotestcolumns'),
('s'), ('b'), ('a'), ('noartist'), ('catalog'),
('repair'), ('lines'), ('set'), ('misc'),
('alt'), ('editteam'), ('mastering'), ('bloopers'),
('beeps'), ('qa end'), ('edgecase'), ('sparse'),
('verbose one'), ('closingact'), ('player'), ('strange'),
('oddities'), ('controls'), ('nulls'), ('dots'),
('keys'), ('hybrid'), ('the end');

-- =========================================
-- SONGS
-- =========================================
CREATE TABLE songs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  artist_id INT NOT NULL,
  mp3_data LONGBLOB NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_song_title_artist (title, artist_id),
  CONSTRAINT fk_songs_artist
    FOREIGN KEY (artist_id)
    REFERENCES artists(id)
    ON DELETE RESTRICT
    ON UPDATE CASCADE
);

INSERT INTO songs (title, artist_id, mp3_data) VALUES
('Test Song', 1, FROM_BASE64('U29tZQ==')),
('Broken Loop', 1, FROM_BASE64('QnJva2Vu')),
('Sunny Day', 2, FROM_BASE64('QXVkaW8=')),
('Sunny Day (Acoustic)', 2, FROM_BASE64('U3Vubnk=')),
('Duplicate Artist', 2, FROM_BASE64('RHVwbA==')),
('Night Drive', 3, FROM_BASE64('VGVzdA==')),
('Overshot', 3, FROM_BASE64('T3ZlcnM=')),
('Neon Drive (Remastered)', 3, FROM_BASE64('UmVtYXN0')),
('Coffee Break', 4, FROM_BASE64('QmFzZTY0')),
('Coffee Break (Short)', 4, FROM_BASE64('Q29mZg==')),
('Rainy Window', 5, FROM_BASE64('Q2xpcA==')),
('Rainy Window (Edit)', 5, FROM_BASE64('UmFpbg==')),
('Short Clip', 6, FROM_BASE64('TW9jaw==')),
('Clip One', 6, FROM_BASE64('Q2xpcDE=')),
('Clip Two', 6, FROM_BASE64('Q2xpcDI=')),
('Ambient Space', 7, FROM_BASE64('U2hvcnQ=')),
('Ambient Space - Extended', 7, FROM_BASE64('RXh0ZW5k')),
('Ambient 1', 7, FROM_BASE64('QW1iaWVy')),
('Ambient 2', 7, FROM_BASE64('QW1iaWVyMg==')),
('Tiny Loop', 8, FROM_BASE64('QmVhdA==')),
('Tiny Loop (v2)', 8, FROM_BASE64('VHYy')),
('Loop 1', 8, FROM_BASE64('TG9vcDE=')),
('Loop 2', 8, FROM_BASE64('TG9vcDI=')),
('Loop Short', 8, FROM_BASE64('TG9vc1M=')),
('Loop Long', 8, FROM_BASE64('TG9vc0xvZw==')),
('Loop-Repeat', 8, FROM_BASE64('UmVwZWF0')),
('Base64 Jam', 9, FROM_BASE64('QXVkaW8x')),
('Base64 Jam - Live', 9, FROM_BASE64('TGl2ZQ=='));

-- =========================================
-- SONGS BACKUP (CORREGIDO - BUG #12)
-- =========================================
CREATE TABLE songs_backup (
  id INT AUTO_INCREMENT PRIMARY KEY,
  original_song_id INT NOT NULL,
  title VARCHAR(200) NOT NULL,
  artist_id INT NOT NULL,
  mp3_data LONGBLOB NOT NULL,
  backup_note VARCHAR(255) NOT NULL DEFAULT 'periodic backup',
  backed_up_by VARCHAR(100) NOT NULL DEFAULT 'system',
  backed_up_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_songs_backup_song
    FOREIGN KEY (original_song_id)
    REFERENCES songs(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT fk_songs_backup_artist
    FOREIGN KEY (artist_id)
    REFERENCES artists(id)
    ON DELETE RESTRICT
    ON UPDATE CASCADE
);

INSERT INTO songs_backup (original_song_id, title, artist_id, mp3_data, backup_note, backed_up_by)
SELECT id, title, artist_id, mp3_data, 'initial import backup', 'import-script'
FROM songs;

-- =========================================
-- FILE INDEX
-- =========================================
CREATE TABLE file_index (
  id INT AUTO_INCREMENT PRIMARY KEY,
  song_id INT NOT NULL,
  file_path VARCHAR(500),
  mp3_data LONGBLOB,
  note VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_file_index_song
    FOREIGN KEY (song_id)
    REFERENCES songs(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE
);

INSERT INTO file_index (song_id, file_path, mp3_data, note) VALUES
(1, '/uploads/test_song.mp3', NULL, 'stored on filesystem'),
(2, NULL, FROM_BASE64('U29tZUF1ZGlvSW5JbmRleA=='), 'stored directly in index');

-- =========================================
-- PLAYLISTS
-- =========================================
CREATE TABLE playlists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  created_by VARCHAR(100) NOT NULL DEFAULT 'guest',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE playlist_songs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  playlist_id INT NOT NULL,
  song_id INT NOT NULL,
  position INT NOT NULL DEFAULT 1,
  CONSTRAINT fk_pl_songs_playlist
    FOREIGN KEY (playlist_id)
    REFERENCES playlists(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT fk_pl_songs_song
    FOREIGN KEY (song_id)
    REFERENCES songs(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  UNIQUE KEY uk_pl_song (playlist_id, song_id)
);

INSERT INTO playlists (name, created_by) VALUES
('Mis Favoritas', 'admin'),
('Chill Mix',     'user');

INSERT INTO playlist_songs (playlist_id, song_id, position) VALUES
(1, 1, 1),
(1, 3, 2),
(2, 2, 1);
