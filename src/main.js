import { Game } from './game/game.js';

let game = null;
try {
  game = new Game();
} catch (e) {
  // (Game has already put a message on the boot screen)
  console.error(e);
}
if (game) {
  window.__game = game;
  game.run();
  game
    .load()
    .then(() => game.showTitle())
    .catch((e) => {
      console.error(e);
      game.ui.error('Failed to load: ' + (e && e.message ? e.message : e));
    });
}
