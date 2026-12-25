// Renderer for the static SVG already checked by render.py. No web or browser session.
import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let sharp;
try {sharp=require('sharp');}
catch {throw new Error('SVG previews need sharp in a local node_modules or NODE_PATH. See references/authoring.md.');}
const width=Number(process.argv[2]);
const data=fs.readFileSync(0);
const meta=await sharp(data).metadata();
const density=Math.min(100000,Math.max(1,Math.ceil(72*width/meta.width)));
await sharp(data,{density}).resize({width}).flatten({background:'#ffffff'}).png().toFile(process.argv[3]);
console.log(`sharp ${sharp.versions.sharp} / librsvg ${sharp.versions.rsvg}`);
