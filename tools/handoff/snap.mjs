// node snap.mjs <name> <port>  builds the current game into its own folder and serves it there until killed
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url'
const G=process.env.HOME+'/Desktop/Iron Renaissance/game', [,,name,port]=process.argv, out=`/private/tmp/claude-501/s/039755393271/scratchpad/snap-${name}`
process.chdir(G); const v=await import(pathToFileURL(path.join(G,'node_modules/vite/dist/node/index.js')).href)
await v.build({root:G,logLevel:'error',build:{outDir:out,emptyOutDir:true,copyPublicDir:false}})
for(const f of fs.readdirSync(G+'/public')) if(!fs.existsSync(out+'/'+f)) fs.symlinkSync(G+'/public/'+f,out+'/'+f)
if(port){const s=await v.preview({root:G,build:{outDir:out},preview:{port:+port,strictPort:true}}); console.log('READY http://localhost:'+port, 'pid', process.pid)}
