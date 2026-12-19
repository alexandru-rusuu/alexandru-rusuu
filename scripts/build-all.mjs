// Rebuilds the whole neofetch card from the photo, in order:
//   build-mask.py -> build-ascii.py -> build-terminal.mjs
// Needs assets/photo.png locally (it is git-ignored). Pass --skip-mask to reuse assets/mask.png.
// Run: node scripts/build-all.mjs
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const python = process.platform === 'win32' ? 'python' : 'python3';

if (!existsSync(join(root, 'assets/photo.png'))) {
  console.error('assets/photo.png is missing: put the source photo there first.');
  process.exit(1);
}

const steps = [
  ...(process.argv.includes('--skip-mask') ? [] : [[python, 'scripts/build-mask.py']]),
  [python, 'scripts/build-ascii.py'],
  [process.execPath, 'scripts/build-terminal.mjs'],
];

for (const [cmd, script] of steps) {
  console.log(`> ${script}`);
  const r = spawnSync(cmd, [script], { cwd: root, stdio: ['ignore', 'ignore', 'inherit'] });
  if (r.status !== 0) { console.error(`${script} failed (exit ${r.status ?? r.error?.message})`); process.exit(1); }
}
console.log('assets/terminal.svg is up to date.');
