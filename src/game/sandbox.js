// Sandbox "chapter" for zones with no story yet (?zone=<id>): spawn, walk,
// look. Same interface as Chapter1 so Game does not care which it runs.
export class Sandbox {
  constructor(game) {
    this.g = game;
    this.flags = {};
    this.seq = null;
    this.captures = 0;
    this.timers = [];
    this.checkpoint = null;
    this.entityCtx = {};
  }
  start() {
    const g = this.g, z = g.level;
    const sp = z.feature('spawn') || { pos: [z.W / 2, z.D / 2], yaw: 0 };
    g.player.spawn(sp.pos[0], sp.pos[sp.pos.length - 1], sp.yaw ?? 0);
    g.rig.snap(g.player);
    g.entity.despawn();
    g.soundscape.start();
    g.ui.osd('tl', '▶ ' + g.ui.s.playOsd, 2500);
  }
  update() {}
  capture() {}
  interact() {}
  setCheckpoint() {}
  restoreCheckpoint() {
    this.start();
  }
  abortSeq() {
    this.seq = null;
    this.g.player.frozen = false;
    this.g.player.lookLocked = false;
  }
}
