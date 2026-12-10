window.cap=async(id,n=4,off=0,lv=1)=>{window.treasureLv=()=>lv;await new Promise(r=>{const f=()=>window.Stage?r():setTimeout(f,300);f()});
 document.querySelector('.card[data-id='+id+']').click();await new Promise(r=>setTimeout(r,900));
 for(let i=0;i<n;i++){Stage.orbit(off+i*2*Math.PI/n);await new Promise(r=>setTimeout(r,300));
  await new Promise(r=>requestAnimationFrame(()=>{document.getElementById('c').toBlob(b=>fetch('http://127.0.0.1:8766/save?n='+id+'_'+i+'.png',{method:'POST',body:b,mode:'no-cors'}).then(r))}))}
 document.getElementById('vClose').click();return 'ok'};
