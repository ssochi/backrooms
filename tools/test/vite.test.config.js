// Dev server for automated tests: same config, no HMR, so edits made while a
// headless test is running do not reload its page.
import base from '../../vite.config.js';
export default {
  ...base,
  root: new URL('../..', import.meta.url).pathname,
  server: { ...(base.server || {}), port: 5174, strictPort: true, hmr: false },
};
