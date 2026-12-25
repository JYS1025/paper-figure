/** Build, finalize and proof the current paper examples in fresh directories. */
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const repo=fileURLToPath(new URL('../',import.meta.url));
const skill=path.join(repo,'skills/paper-figure');
const {PRESENTATIONS_SKILL_DIR:host,FIGURE_PYTHON:python}=process.env;
const [output,work]=process.argv.slice(2).map(p=>path.resolve(p));
if(!host||!python||!output||!work)throw Error('Use run-paper-examples.sh OUT WORK');
const tools=path.join(host,'container_tools');
const {finalizePresentation}=await import(pathToFileURL(path.join(tools,'artifact_tool_utils.mjs')).href);
const names=process.argv.slice(4);
const jobs=[
  {name:'coarsening',size:[1008*9525,414*9525],families:['Arial']},
  {name:'token-encoding',size:[178*36000,51*36000],families:['Arial']},
  {name:'chirp'},
  {name:'tracking-ablation'},
  {name:'neighborhoods',size:[1008*9525,382*9525],families:['Arial']},
];
for(const name of names)if(!jobs.some(job=>job.name===name))throw Error('Unknown example: '+name);
for(const dir of [output,work]){
  await fs.mkdir(path.dirname(dir),{recursive:true});
  await fs.mkdir(dir);
}
const readJSON=async p=>JSON.parse(await fs.readFile(p,'utf8'));
const copy=(a,b)=>fs.copyFile(a,b,fs.constants.COPYFILE_EXCL);
const summary=[];
for(const {name,size,families} of jobs){
  if(names.length&&!names.includes(name))continue;
  const candidate=path.join(work,name);
  const contract=path.join(candidate,name+'.contract.json');
  if(name==='tracking-ablation'){
    const folder=path.join(skill,'examples','tracking');
    await fs.mkdir(candidate);
    execFileSync(python,[path.join(folder,'draw_tracking.py'),path.join(candidate,name+'.svg')],{stdio:'inherit'});
    await copy(path.join(folder,'fixture.contract.json'),contract);
  }else{
    execFileSync(process.execPath,[path.join(skill,'examples',name+'.mjs'),candidate],{stdio:'inherit'});
  }
  await copy(contract,path.join(output,name+'.contract.json'));
  if(size){
    await finalizePresentation({
      workspaceDir:process.cwd(),candidatePath:path.join(candidate,name+'.pptx'),
      finalPath:path.join(output,name+'.pptx'),pythonExecutable:python,
      integrityValidatorPath:path.join(tools,'inspect_presentation_package_integrity.py'),
      layoutValidatorPath:path.join(tools,'inspect_presentation_layout_geometry.py'),
      layoutArgs:['--expected-slide-size-emu',size.join(',')],explicitTotalSlideCount:1,
      fontPolicy:{basis:'design',families},verifyArtifactToolImport:true,
      receiptPath:path.join(candidate,'finalization.json'),
    });
  }
  await copy(path.join(candidate,name+'.svg'),path.join(output,name+'.svg'));
  for(const ext of size?['svg','pptx']:['svg']){
    const qa=path.join(candidate,ext),file=name+'.'+ext;
    execFileSync(python,[path.join(skill,'scripts/render.py'),path.join(output,file),qa,'--contract',contract],{stdio:'inherit'});
    const r=await readJSON(path.join(qa,'render.json')),s=(await readJSON(path.join(qa,'inspect.json'))).slides[0];
    const measured=ext==='pptx'?(await readJSON(path.join(qa,'printed-text.json'))).pages?.[0]:undefined;
    summary.push({file,sha256:r.sourceSha256,renderer:r.renderer,publicationWidthMm:r.publicationWidthMm,
      previewWidthPx:r.publicationWidthPx,counts:s.counts,checksPassed:r.checksPassed,warnings:r.warnings,
      textPt:measured?.printedPtRange||s.typography.printedPtRange,
      textMeasurement:measured?'PDF glyph sizes':'declared sizes at placement width',fonts:measured?.fonts});
    if(!size||ext==='pptx')await copy(path.join(qa,'slide-1.png'),path.join(output,name+'.png'));
  }
}
await fs.writeFile(path.join(output,'checks.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(`Review print-size and grayscale proofs in ${work} before publishing.`);
