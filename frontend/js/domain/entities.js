export class Song {
  constructor({ id, title, artist }) {
    this.id     = id;
    this.title  = title;
    this.artist = artist;
  }
}
 
export class SongBackup {
  constructor({ id, title, backed_up_by, backed_up_at }) {
    this.id          = id;
    this.title       = title;
    this.backedUpBy  = backed_up_by;
    this.backedUpAt  = backed_up_at;
  }
}
 