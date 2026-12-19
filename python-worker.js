
let py;
self.onmessage=async({data:d})=>{
 if(d.type!=='run')return;
 try{
  importScripts('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js');
  py=await loadPyodide({indexURL:'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'});
  self.postMessage({type:'ready'});
  for(let i=0;i<d.tests.length;i++){
   let out='',err='';
   py.setStdout({batched:v=>{out=(out+v+'\n').slice(0,16000)}});
   py.setStderr({batched:v=>{err=(err+v+'\n').slice(0,16000)}});
   const ns=py.runPython('dict()');
   try{
    ns.set('__pf_code',d.code);ns.set('__pf_input',d.tests[i].input);
    await py.runPythonAsync("import sys, io\nsys.stdin = io.StringIO(__pf_input + '\\n')\ntry:\n    exec(compile(__pf_code, 'solution.py', 'exec'), {'__name__':'__main__'})\nexcept SystemExit as e:\n    if e.code not in (None, 0):\n        raise\n",{globals:ns});
   }catch(e){err=String(e).slice(0,16000)}finally{ns.destroy()}
   self.postMessage({type:'case',index:i,output:out,error:err||null});
  }
  self.postMessage({type:'done'});
 }catch(e){self.postMessage({type:'error',error:String(e).slice(0,3000)})}
};