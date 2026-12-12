import { Game } from './game/game.js';

const game = new Game();
window.__game = game;
game.run();
game
  .load()
  .then(() => game.showTitle())
  .catch((e) => {
    console.error(e);
    game.ui.error('Failed to load: ' + (e && e.message ? e.message : e));
  });
