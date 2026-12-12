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
        this.requestLock();
        this.dragging = true;
      }
    });
    window.addEventListener('mouseup', (e) => {
      this.buttons &= ~(1 << e.button);
      if (e.button === 0) this.dragging = false;
    });
    window.addEventListener('mousemove', (e) => {
      if (!this.enabled) return;
      if (this.locked || (this.lockFailed && this.dragging)) {
        this.mouseDX += e.movementX || 0;
        this.mouseDY += e.movementY || 0;
      }
    });
    document.addEventListener('pointerlockchange', () => {
      this.locked = document.pointerLockElement === this.el;
      if (this.onLockChange) this.onLockChange(this.locked);
    });
    document.addEventListener('pointerlockerror', () => {
      this.lockFailed = true;
    });
  }

  requestLock() {
    if (this.lockFailed) return;
    try {
      const p = this.el.requestPointerLock({ unadjustedMovement: false });
      if (p && p.catch) p.catch(() => (this.lockFailed = true));
    } catch (e) {
      this.lockFailed = true;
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
