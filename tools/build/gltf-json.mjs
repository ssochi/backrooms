// Build step: rewrite every .glb in the output as standard glTF JSON with its
// buffer embedded as base64 (<name>.gltf.json). Some static hosts serve only
// common web types (JSON yes, GLB no). src/core/assets.js loads these in
// production builds and rebuilds the GLB in memory, so no data: URL is fetched.
import fs from 'node:fs';
import path from 'node:path';

const MAGIC = 0x46546c67; // 'glTF'
const JSON_CHUNK = 0x4e4f534a;
const BIN_CHUNK = 0x004e4942;

export function glbToGltfJson(buf) {
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  if (dv.getUint32(0, true) !== MAGIC || dv.getUint32(4, true) !== 2) throw new Error('not a glTF 2 binary');
  let off = 12;
  let json = null;
  let bin = null;
  while (off + 8 <= buf.length) {
    const len = dv.getUint32(off, true);
    const type = dv.getUint32(off + 4, true);
    const data = buf.subarray(off + 8, off + 8 + len);
    if (type === JSON_CHUNK) json = JSON.parse(Buffer.from(data).toString('utf8'));
    else if (type === BIN_CHUNK) bin = data;
    off += 8 + len;
  }
  if (!json) throw new Error('no JSON chunk');
  if (bin) {
    if (!json.buffers || json.buffers.length !== 1 || json.buffers[0].uri) throw new Error('expected one GLB-stored buffer');
    const b = json.buffers[0];
    b.uri = 'data:application/octet-stream;base64,' + Buffer.from(bin.subarray(0, b.byteLength)).toString('base64');
  }
  return JSON.stringify(json);
}

/** Vite plugin: convert after the bundle (and public/) is written */
export function gltfJsonPlugin() {
  let outDir = 'dist';
  return {
    name: 'glb-to-gltf-json',
    apply: 'build',
    configResolved(c) {
      outDir = path.resolve(c.root, c.build.outDir);
    },
    closeBundle() {
      let n = 0;
      const walk = (d) => {
        for (const e of fs.readdirSync(d, { withFileTypes: true })) {
          const p = path.join(d, e.name);
          if (e.isDirectory()) walk(p);
          else if (p.endsWith('.glb')) {
            fs.writeFileSync(p.replace(/\.glb$/, '.gltf.json'), glbToGltfJson(fs.readFileSync(p)));
            fs.unlinkSync(p);
            n++;
          }
        }
      };
      walk(outDir);
      console.log(`glb-to-gltf-json: ${n} models`);
    },
  };
}
