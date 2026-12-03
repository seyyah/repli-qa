import { createServer } from 'node:http';
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import { extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { routeQuestion } from './src/router.js';

const root=fileURLToPath(new URL('.',import.meta.url)).replace(/[\\/]+$/,'');
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.css':'text/css; charset=utf-8','.wav':'audio/wav'};

try{
  const env=readFileSync(resolve(root,'.env'),'utf8');
  for(const line of env.split(/\r?\n/)){
    const match=line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if(match&&!process.env[match[1]])process.env[match[1]]=match[2].replace(/^['"]|['"]$/g,'');
  }
}catch{}

const server=createServer(async(request,response)=>{
  response.setHeader('X-Content-Type-Options','nosniff');
  response.setHeader('Referrer-Policy','no-referrer');
  if(request.url==='/api/recommend'&&request.method==='POST'){
    let raw='';
    for await(const chunk of request){raw+=chunk;if(raw.length>4096){response.writeHead(413).end('Request too large');return}}
    try{
      const body=JSON.parse(raw);
      if(typeof body.question!=='string'||body.question.length>240)throw new Error('Soru 240 karakteri aşmamalı.');
      const route=await routeQuestion(body.question,{apiKey:process.env.OPENROUTER_API_KEY||'',model:process.env.OPENROUTER_MODEL||'qwen/qwen3-8b',mood:typeof body.mood==='string'?body.mood:''});
      response.writeHead(200,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}).end(JSON.stringify(route));
    }catch(error){
      response.writeHead(400,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}).end(JSON.stringify({error:error.message}));
    }
    return;
  }
  if(request.method!=='GET'&&request.method!=='HEAD'){response.writeHead(405).end('Method not allowed');return}
  const pathname=new URL(request.url,'http://localhost').pathname;
  let requested;
  try{requested=decodeURIComponent(pathname==='/'?'/index.html':pathname)}catch{response.writeHead(400).end('Bad path');return}
  if(requested.split('/').some(part=>part.startsWith('.'))){response.writeHead(404).end('Not found');return}
  const file=resolve(root,`.${requested}`);
  if(file!==root&&!file.startsWith(root+sep)){response.writeHead(403).end('Forbidden');return}
  if(!existsSync(file)||!statSync(file).isFile()){response.writeHead(404).end('Not found');return}
  response.writeHead(200,{'Content-Type':mime[extname(file)]??'application/octet-stream','Cache-Control':'no-cache'});
  if(request.method==='HEAD')response.end();else createReadStream(file).pipe(response);
});

const port=Number(process.env.PORT||4173);
server.listen(port,'127.0.0.1',()=>console.log(`Mozart'a Sor: http://127.0.0.1:${port}`));
