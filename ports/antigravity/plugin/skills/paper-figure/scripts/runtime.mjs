import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const require=createRequire(import.meta.url);
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
function detectPython() {
  if(process.env.FIGURE_PYTHON)return process.env.FIGURE_PYTHON;
  for(const candidate of [path.join(root,'.venv','bin','python'),path.join(root,'.venv','Scripts','python.exe')]) {
    if(fs.existsSync(candidate))return candidate;
  }
  return 'python3';
}
export function pptxgen() {
  try { const lib=require('pptxgenjs'); return lib.default||lib; }
  catch (error) { throw new Error('PptxGenJS is unavailable. Use existing host packages, or install this skill package locally where permitted. See references/antigravity-environment.md.', {cause:error}); }
}
export const python=detectPython();
