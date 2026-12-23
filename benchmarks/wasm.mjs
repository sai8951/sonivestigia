import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = fileURLToPath(new URL('../',import.meta.url));
const [, , target, seconds] = process.argv;
const start = performance.now();
const {loadPyodide} = await import('../../vox-picta/dist/runtime/pyodide/pyodide.mjs');
const py = await loadPyodide();
await py.loadPackage('numpy', {messageCallback:()=>{}});
const runtime_ms = performance.now()-start;
globalThis.heapBytes = () => py._module.HEAP8.byteLength;
globalThis.peakBytes = () => process.resourceUsage().maxRSS*1024;
const src = path.resolve(root,target==='vox_picta'?'../vox-picta/src':'src');
function copy(dir) {
    py.FS.mkdirTree('/src/'+dir);
    for (const f of fs.readdirSync(path.join(src,dir),{withFileTypes:true})) {
        const name = dir+'/'+f.name;
        if (f.isDirectory() && !f.name.startsWith('_')) copy(name);
        else if (name.endsWith('.py')) py.FS.writeFile('/src/'+name,fs.readFileSync(path.join(src,name)));
    }
}
copy(target);
if (['omnia_stream','omnia_low'].includes(seconds)) {
    py.FS.writeFile('/src/windows.py', fs.readFileSync(new URL('./windows.py', import.meta.url)));
}
py.setStdout({batched:line=>console.log(JSON.stringify({...JSON.parse(line),runtime_ms,pyodide:py.version}))});
py.runPython('import sys; sys.argv = '+JSON.stringify(['stream.py',target,seconds,...process.argv.slice(4)]));
py.runPython("sys.path.insert(0, '/src')");
const script = ['accuracy','capture','events','windows','omnia_stream','omnia_low','omnia_periodic'].includes(seconds) ? './'+seconds+'.py' : './stream.py';
py.runPython(fs.readFileSync(new URL(script,import.meta.url),'utf8'));
