// Keyboard / mouse input with pointer lock, plus a drag-to-look fallback for
// embedded contexts where pointer lock is unavailable.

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
    this.dragging = false;
    this.enabled = false;
    this.sensitivity = 1.0;
    this.invertY = false;
    this.onLockChange = null;

    window.addEventListener('keydown', (e) => {
      if (e.repeat) return;
      const k = e.code;
      this.keys.add(k);
      this.pressed.add(k);
      if (this.enabled && ['Space', 'ArrowUp', 'ArrowDown', 'Tab', 'ControlLeft'].includes(k)) e.preventDefault();
    });
    window.addEventListener('keyup', (e) => this.keys.delete(e.code));
    window.addEventListener('blur', () => {
      this.keys.clear();
      this.buttons = 0;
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
      if (e.button === 0) this.dragging = false;
    });
    window.addEventListener('mousemove', (e) => {
      if (!this.enabled) return;
      // without pointer lock (refused, or the frame forbids it) drag to look
      if (this.locked || this.dragging) {
        this.mouseDX += e.movementX || 0;
        this.mouseDY += e.movementY || 0;
      }
    });
    document.addEventListener('pointerlockchange', () => {
      this.locked = document.pointerLockElement === this.el;
      if (this.locked) {
        this.lockFailed = false;
        this.gestureFails = 0;
      }
      if (this.onLockChange) this.onLockChange(this.locked);
    });
    document.addEventListener('pointerlockerror', () => {
      this.lockFailed = true;
    });
    this.gestureFails = 0;
    this.lockUnavailable = false;
  }

  /** ask for pointer lock; only reliable from a click handler (gesture=true) */
  requestLock(gesture = false) {
    if (this.lockUnavailable || this.locked) return;
    const fail = () => {
      this.lockFailed = true; // drag-to-look until a lock succeeds
      if (gesture && ++this.gestureFails >= 3) this.lockUnavailable = true;
    };
    try {
      const p = this.el.requestPointerLock();
      if (p && p.catch) p.catch(fail);
    } catch (e) {
      fail();
    }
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
  endFrame() {
    this.pressed.clear();
    this.clicked.clear();
  }
}
