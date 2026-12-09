// Build EndSem_Presentation.pptx (one image per slide + notes). Usage: pdftoppm -png -scale-to-x 1920 -scale-to-y 1080 EndSem_Presentation.pdf IMGDIR/p && node make_pptx.js IMGDIR SPEAKER_NOTES.md EndSem_Presentation.pptx  (needs: npm i pptxgenjs)
const pptxgen=require('pptxgenjs');const fs=require('fs');const path=require('path');
const [,,imgdir,notesmd,out]=process.argv;
const md=fs.readFileSync(notesmd,'utf8');
const notes={};md.split(/^## /m).slice(1).forEach(b=>{const m=b.match(/^(\d+)\.\s[^\n]*\n([\s\S]*)/);if(m)notes[+m[1]]=m[2].trim();});
const pres=new pptxgen();pres.layout='LAYOUT_16x9';pres.title='Wideband MIMO antenna with metasurface';
const imgs=fs.readdirSync(imgdir).filter(f=>f.endsWith('.png')).sort();
imgs.forEach((f,i)=>{const s=pres.addSlide();s.addImage({path:path.join(imgdir,f),x:0,y:0,w:10,h:5.625,altText:'Slide '+(i+1)});if(notes[i+1])s.addNotes(notes[i+1]);});
pres.writeFile({fileName:out}).then(()=>console.log('wrote',out,imgs.length,'slides,',Object.keys(notes).length,'notes'));
