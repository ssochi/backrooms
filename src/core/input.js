// Keyboard / mouse input with pointer lock, plus a drag-to-look fallback for
// embedded contexts where pointer lock is unavailable.

// keys whose browser default (scrolling the page around the game, moving
// focus) must not fire while the game has the keyboard
const GAME_KEYS = new Set(['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab', 'PageUp', 'PageDown', 'Home', 'End']);

export class Input {
  constructor(element) {
    this.el = element;
    this.keys = new Set();
    this.pressed = new Set(); // keys pressed since last frame
    this.mouseDX = 0;
    this.mouseDY = 0;
    this.buttons = 0;
    this.clicked = new Set();
    this.locked = false;
    this.lockFailed = false;
    this.lockUnavailable = false; // the frame forbids pointer lock: drag to look
    this.dragging = false;
    this.enabled = false;
    this.sensitivity = 1.0;
    this.invertY = false;
    this.onLockChange = null;
    this.onLockRefused = null;
    this._strikes = 0;
    this._skipMoves = 0;

    window.addEventListener('keydown', (e) => {
      if (this.enabled && GAME_KEYS.has(e.code)) e.preventDefault();
      if (e.repeat) return;
      const k = e.code;
      this.keys.add(k);
      this.pressed.add(k);
    });
    window.addEventListener('keyup', (e) => this.keys.delete(e.code));
    window.addEventListener('blur', () => {
      this.keys.clear();
      this.buttons = 0;
      this.dragging = false;
      this.mouseDX = this.mouseDY = 0;
    });
    element.addEventListener('contextmenu', (e) => e.preventDefault());
    element.addEventListener('mousedown', (e) => {
      this.buttons |= 1 << e.button;
      this.clicked.add(e.button);
      if (this.enabled && !this.locked) {
        this.requestLock(true);
        this.dragging = true;
      }
    });
    window.addEventListener('mouseup', (e) => {
      this.buttons &= ~(1 << e.button);
      // drag-look lasts while any button is held (right-drag aims while zoomed)
      if ((e.buttons & 7) === 0) this.dragging = false;
    });
    window.addEventListener('mousemove', (e) => {
      if (!this.enabled) return;
      // without pointer lock (refused, or the frame forbids it) drag to look
      if (!(this.locked || this.dragging)) return;
      const mx = e.movementX || 0, my = e.movementY || 0;
      // the first event after the lock engages, and absurd jumps, are bogus on
      // some browser / mouse combinations: never let them spin the view
      if (this._skipMoves > 0) {
        this._skipMoves--;
        return;
      }
      if (Math.abs(mx) > 1500 || Math.abs(my) > 1500) return;
      this.mouseDX += mx;
      this.mouseDY += my;
    });
    document.addEventListener('pointerlockchange', () => {
      this.locked = document.pointerLockElement === this.el;
      if (this.locked) {
        this.lockFailed = false;
        this._strikes = 0;
        this._skipMoves = 1;
      }
      if (this.onLockChange) this.onLockChange(this.locked);
    });
    document.addEventListener('pointerlockerror', () => {
      // browsers whose request returns no promise only report this event; after
      // a click it means the frame does not allow the lock at all
      if (!this._promiseApi && this._reqGesture && performance.now() - this._reqAt < 1500) this.lockUnavailable = true;
      this._refused();
    });
  }

  /** ask for pointer lock; only reliable from a click or key handler (gesture=true) */
  requestLock(gesture = false) {
    if (this.lockUnavailable || this.locked) return;
    this._reqAt = performance.now();
    this._reqGesture = gesture;
    let p;
    try {
      p = this.el.requestPointerLock();
    } catch (e) {
      this._judge(e, gesture);
      return;
    }
    this._promiseApi = !!(p && p.catch);
    if (this._promiseApi) p.catch((e) => this._judge(e, gesture));
  }

  /** sort a refusal: the sandbox says no for good; "no gesture" and Chrome's
   *  1.25 s cooldown after the user's Esc are temporary (the next click works) */
  _judge(err, gesture) {
    const msg = String((err && (err.message || err.name)) || err || '');
    if (/sandbox|allow-pointer-lock/i.test(msg)) this.lockUnavailable = true;
    else if (gesture && !/gesture|exited the lock|activation/i.test(msg) && ++this._strikes >= 3) this.lockUnavailable = true;
    this._refused();
  }

  _refused() {
    this.lockFailed = true; // drag-to-look until a lock succeeds
    if (this.onLockRefused) this.onLockRefused();
  }

  exitLock() {
    if (document.pointerLockElement) document.exitPointerLock();
  }

  down(code) {
    return this.keys.has(code);
  }
  hit(code) {
    return this.pressed.has(code);
  }
  mouse(btn) {
    return (this.buttons & (1 << btn)) !== 0;
  }
  consumeLook() {
    const s = 0.0022 * this.sensitivity;
    const dx = this.mouseDX * s;
    const dy = this.mouseDY * s * (this.invertY ? -1 : 1);
    this.mouseDX = 0;
    this.mouseDY = 0;
    return [dx, dy];
  }
  /** throw away mouse travel made while the game was not looking */
  discardLook() {
    this.mouseDX = 0;
    this.mouseDY = 0;
  }
  endFrame() {
    this.pressed.clear();
    this.clicked.clear();
  }
}
