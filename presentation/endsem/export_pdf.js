// Export the HTML deck to a 1920x1080-per-page PDF.  Run: node presentation/endsem/export_pdf.js
const {chromium}=require('playwright');
const path=require('path');
(async()=>{
  const dir=__dirname;
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  await p.goto('file://'+path.join(dir,'index.html'));
  await p.evaluate(()=>document.fonts.ready);
  await p.waitForTimeout(500);
  await p.pdf({path:path.join(dir,'EndSem_Presentation.pdf'),width:'1920px',height:'1080px',printBackground:true,preferCSSPageSize:true});
  await b.close();console.log('wrote EndSem_Presentation.pdf');
})();
