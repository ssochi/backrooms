// DOM overlays: boot, title, pause, settings, notes, VCR on-screen display,
// hints and end cards. Everything is positioned inside the 4:3 picture.
import { STRINGS, detectLang } from './strings.js';

const $ = (id) => document.getElementById(id);

export class UI {
  constructor() {
    this.lang = detectLang();
    this.frame = $('frame');
    this.screens = ['boot', 'title', 'pause', 'settings', 'credits', 'note', 'card', 'levels'];
    this.settings = this._loadSettings();
    this._osdTimers = {};
    this.hintT = 0;
    this.onSettings = null;
    this.onLang = null;
    // a first size for the boot screen, before the renderer lays the frame out
    const h0 = Math.min(window.innerHeight, window.innerWidth * 0.75) || 480;
    document.documentElement.style.setProperty('--vh', h0 + 'px');
    document.documentElement.style.setProperty('--vw', (h0 * 4) / 3 + 'px');
    this.applyLang();
    this._wireSettings();
  }

  get s() {
    return STRINGS[this.lang];
  }

  _loadSettings() {
    const def = { sensitivity: 1, volume: 0.85, brightness: 0.35, invertY: false };
    try {
      return { ...def, ...JSON.parse(localStorage.getItem('br_settings') || '{}') };
    } catch (e) {
      return def;
    }
  }
  saveSettings() {
    try {
      localStorage.setItem('br_settings', JSON.stringify(this.settings));
      localStorage.setItem('br_lang', this.lang);
    } catch (e) {
      /* */
    }
    if (this.onSettings) this.onSettings(this.settings);
  }

  setLang(l) {
    this.lang = l;
    this.applyLang();
    this.saveSettings();
    if (this.onLang) this.onLang(l);
  }

  applyLang() {
    const s = this.s;
    document.documentElement.lang = this.lang === 'zh' ? 'zh-CN' : 'en';
    $('t-title').textContent = s.title;
    $('t-sub').textContent = s.subtitle;
    $('b-play').textContent = '▶ ' + s.play;
    $('b-lang').textContent = s.language + ': ' + s.langName;
    $('b-settings').textContent = s.settings;
    $('b-credits').textContent = s.credits;
    $('t-controls').textContent = s.controls;
    $('t-warn').textContent = s.headphones;
    $('boot-warn').textContent = s.headphones;
    $('p-resume').textContent = '▶ ' + s.resume;
    $('p-restart').textContent = '◀◀ ' + s.restart;
    $('p-settings').textContent = s.settings;
    $('p-quit').textContent = '⏏ ' + s.quit;
    $('p-controls').textContent = s.controls;
    $('s-sens-l').textContent = s.sensitivity;
    $('s-vol-l').textContent = s.volume;
    $('s-bri-l').textContent = s.brightness;
    $('s-back').textContent = s.back;
    $('c-back').textContent = s.back;
    $('c-text').innerHTML = s.creditsText + this._soundCredits(s);
    $('n-close').textContent = s.close;
    this._updateInvert();
  }

  /** every recording used, from the audio manifest (CC BY ones first) */
  setAudioManifest(manifest) {
    this.audioManifest = manifest;
    this.applyLang();
  }

  _soundCredits(s) {
    const m = this.audioManifest;
    if (!m) return '';
    const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
    const seen = new Map();
    for (const list of Object.values(m))
      for (const e of list)
        for (const src of e.sources || [e]) if (src.source_url && !seen.has(src.source_url)) seen.set(src.source_url, src);
    const all = [...seen.values()].sort((a, b) => (/BY/.test(b.license) - /BY/.test(a.license)) || a.author.localeCompare(b.author));
    const rows = all.map((e) => {
      const lic = /BY/.test(e.license)
        ? '<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>'
        : 'CC0';
      return `<div class="cr">“<a href="${esc(e.source_url)}" target="_blank" rel="noopener">${esc(e.title)}</a>” — ${esc(e.author)} · ${lic}</div>`;
    });
    return `<br><br><b>${esc(s.soundsHead)}</b><div class="crlist">${rows.join('')}</div>`;
  }

  _updateInvert() {
    $('s-inv').textContent = this.s.invert + ': ' + (this.settings.invertY ? this.s.on : this.s.off);
  }

  _wireSettings() {
    const sens = $('s-sens'), vol = $('s-vol'), bri = $('s-bri');
    sens.value = this.settings.sensitivity;
    vol.value = this.settings.volume;
    bri.value = this.settings.brightness;
    sens.oninput = () => {
      this.settings.sensitivity = +sens.value;
      this.saveSettings();
    };
    vol.oninput = () => {
      this.settings.volume = +vol.value;
      this.saveSettings();
    };
    bri.oninput = () => {
      this.settings.brightness = +bri.value;
      this.saveSettings();
    };
    $('s-inv').onclick = () => {
      this.settings.invertY = !this.settings.invertY;
      this._updateInvert();
      this.saveSettings();
    };
  }

  show(name) {
    for (const s of this.screens) $(s).classList.toggle('on', s === name);
    this.current = name;
    // a menu over the picture hides the in-picture prompts under it
    this.frame.classList.toggle('covered', !!name && name !== 'note');
  }
  hideAll() {
    this.show(null);
  }

  layout(vp) {
    const f = this.frame;
    f.style.left = vp.x + 'px';
    f.style.top = vp.y + 'px';
    f.style.width = vp.w + 'px';
    f.style.height = vp.h + 'px';
    document.documentElement.style.setProperty('--vh', vp.h + 'px');
    document.documentElement.style.setProperty('--vw', vp.w + 'px');
  }

  boot(progress) {
    const n = 14;
    const k = Math.round(progress * n);
    $('boot-bar').textContent = `${this.s.loading}  ${'█'.repeat(k)}${'░'.repeat(n - k)}  ${Math.round(progress * 100)}%`;
  }

  /** VCR OSD text; side 'tl' | 'tr' | 'center'; ms = 0 keeps it */
  osd(side, text, ms = 2500) {
    const el = $('osd-' + side);
    el.textContent = text;
    clearTimeout(this._osdTimers[side]);
    if (ms > 0) this._osdTimers[side] = setTimeout(() => (el.textContent = ''), ms);
  }

  hint(text, seconds = 5) {
    const el = $('hint');
    el.textContent = text;
    el.style.opacity = text ? 1 : 0;
    this.hintT = seconds;
  }

  prompt(text) {
    const el = $('prompt');
    if (el._t !== text) {
      el._t = text;
      if (text) el.textContent = text;
      el.style.opacity = text ? 0.9 : 0;
    }
  }

  battery(level, lampOn) {
    const el = $('battery');
    const show = lampOn && level < 0.25;
    el.style.opacity = show ? (Math.floor(performance.now() / 500) % 2 ? 0.9 : 0.2) : 0;
    if (show) el.textContent = '▯ ' + this.s.batteryLow;
  }

  /** the typed page: a fallback, or (transcript) the text of a held note */
  note(id, transcript = false) {
    const n = this.s.notes[id];
    if (!n) return;
    $('n-head').textContent = n.head;
    $('n-body').textContent = n.body;
    $('note').classList.toggle('transcript', transcript);
    this.show('note');
    // more text than fits: fade the bottom edge and say how to scroll
    const paper = $('note').querySelector('.paper');
    paper.scrollTop = 0;
    const closeText = transcript ? this.s.transcriptClose : this.s.close;
    const more = paper.scrollHeight > paper.clientHeight + 2;
    paper.classList.toggle('more', more);
    $('n-close').textContent = more ? closeText + '      ' + this.s.scrollCue : closeText;
    if (!paper._wired) {
      paper._wired = true;
      paper.addEventListener('scroll', () => {
        if (paper.scrollTop + paper.clientHeight >= paper.scrollHeight - 2) paper.classList.remove('more');
      });
    }
  }

  /** small control line under a held note */
  readHint(text) {
    const el = $('readhint');
    if (el._t !== text) {
      el._t = text;
      if (text) el.textContent = text;
      el.style.opacity = text ? 0.75 : 0;
    }
  }

  card(text) {
    $('card-text').textContent = text;
    this.show('card');
  }

  update(dt) {
    if (this.hintT > 0) {
      this.hintT -= dt;
      if (this.hintT <= 0) $('hint').style.opacity = 0;
    }
  }

  error(msg) {
    $('err').textContent = msg;
  }

  /** the tape cannot play at all (no WebGL 2): say why on the boot screen */
  fatal(msg, e) {
    $('boot-bar').textContent = msg;
    $('boot-bar').classList.add('fatal');
    $('boot-warn').textContent = '';
    if (e) $('err').textContent = String((e && e.message) || e);
  }
}
