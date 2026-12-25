import {artifact} from './runtime.mjs';

// Resolve the host's half-point grid before laying out a shape, including scripts.
const snap=px=>Math.max(.5,Math.round(px*1.5)/2)/.75;

export async function powerpoint(figure,raw) {
  const {Presentation,PresentationFile}=await artifact();
  const {width,height,title,notes}=figure;
  const presentation=Presentation.create({slideSize:{width,height}});
  const slide=presentation.slides.add();
  slide.background.fill='#FFFFFF';
  slide.speakerNotes.textFrame.setText(`${title}\n${notes}`);
  const richText=[];
  for(const [name,o] of figure.objects) {
    const [left,top,w,h]=o.bounds;
    const position={left,top,width:w,height:h};
    if(o.kind==='image'){
      // Fitting is done once in materialize.py on the encoded picture dimensions.
      slide.images.add({blob:o.bytes,contentType:o.contentType,alt:o.alt,position});
      continue;
    }
    const line={fill:o.stroke,width:o.strokeWidth,style:o.dashed?'dashed':'solid'};
    const sh=slide.shapes.add({name,geometry:o.geometry||'rect',position,fill:o.fill,line});
    if(!o.text)continue;
    const {value,runs,style}=o.text;
    sh.text=runs?runs.map(r=>r.text+(r.breakLine?'\n':'')).join(''):value;
    sh.text.style={...style,fontSize:snap(style.fontSize),autoFit:'none'};
    if(runs) richText.push({name,runs:runs.map(r=>({...r,fontSize:snap(r.fontSize)}))});
  }
  await (await PresentationFile.exportPptx(presentation)).save(raw);
  return {richText,picturesByPosition:true};
}
