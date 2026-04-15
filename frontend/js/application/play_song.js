import { playSong as playerPlay, playBackup as playerPlayBackup } from '../infrastructure/ui/player.js';

export function playSong(id, title) {
  playerPlay(id, title);
}

export function playBackup(id) {
  playerPlayBackup(id);
}