// Build step: join the many small audio files of each folder under
// dist/audio/ into one file per folder (dist/audio/pack/<folder>.mp3) plus an
// index of byte ranges (dist/audio/pack/index.json). Some hosts cap how many
// files one site may hold; this keeps the build well under such a cap.
// src/core/assets.js reads the index in production builds and hands each
// sound its own slice, so the game still decodes one recording at a time.
// (A run of MPEG audio files joined end to end is itself a valid MP3 stream,
// so the joined file is still served as ordinary audio.)
import fs from 'node:fs';
import path from 'node:path';

export function packAudio(outDir) {
  const root = path.join(outDir, 'audio');
  if (!fs.existsSync(root)) return 0;
  const packDir = path.join(root, 'pack');
  fs.mkdirSync(packDir, { recursive: true });
  const index = {};
  let files = 0;
  for (const e of fs.readdirSync(root, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    if (!e.isDirectory() || e.name === 'pack') continue;
    const dir = path.join(root, e.name);
    const parts = [];
    let off = 0;
    const walk = (d, rel) => {
      for (const f of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
        const p = path.join(d, f.name);
        const r = rel + '/' + f.name;
        if (f.isDirectory()) walk(p, r);
        else if (f.name.endsWith('.mp3')) {
          const b = fs.readFileSync(p);
          index['audio/' + r] = [e.name, off, b.length];
          parts.push(b);
          off += b.length;
          fs.unlinkSync(p);
          files++;
        }
      }
    };
    walk(dir, e.name);
    if (parts.length) fs.writeFileSync(path.join(packDir, e.name + '.mp3'), Buffer.concat(parts));
    // drop the now-empty folders
    const prune = (d) => {
      for (const f of fs.readdirSync(d, { withFileTypes: true })) if (f.isDirectory()) prune(path.join(d, f.name));
      if (!fs.readdirSync(d).length) fs.rmdirSync(d);
    };
    prune(dir);
  }
  fs.writeFileSync(path.join(packDir, 'index.json'), JSON.stringify(index));
  return files;
}

/** Vite plugin: pack after the bundle (and public/) is written */
export function packAudioPlugin() {
  let outDir = 'dist';
  return {
    name: 'pack-audio',
    apply: 'build',
    configResolved(c) {
      outDir = path.resolve(c.root, c.build.outDir);
    },
    closeBundle() {
      console.log(`pack-audio: ${packAudio(outDir)} sounds`);
    },
  };
}
