const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const root = __dirname;
const types = {'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.yy':'application/json','.png':'image/png','.jpg':'image/jpeg','.mp4':'video/mp4','.mp3':'audio/mpeg','.ogg':'audio/ogg','.wav':'audio/wav','.woff2':'font/woff2'};
http.createServer((req,res)=>{
  let url;
  try { url=decodeURIComponent(new URL(req.url,'http://localhost').pathname); } catch {res.writeHead(400).end();return;}
  if(url==='/') url='/index.html';
  const file=path.resolve(root,'.'+url);
  if(!file.startsWith(root+path.sep)||!['HEAD','GET'].includes(req.method)){res.writeHead(404).end();return;}
  fs.stat(file,(err,stat)=>{
    if(err||!stat.isFile()){res.writeHead(404).end();return;}
    let first=0,last=stat.size-1;
    const headers={'Content-Type':types[path.extname(file)]||'application/octet-stream','Cache-Control':'no-cache','Accept-Ranges':'bytes'};
    if(req.headers.range){
      const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
      if(!m||(!m[1]&&!m[2])){res.writeHead(416).end();return;}
      first=m[1]? Number(m[1]):Math.max(0,stat.size-Number(m[2]));
      last=m[1]&&m[2]?Math.min(last,Number(m[2])):last;
      if(first>last||first>=stat.size){res.writeHead(416,{'Content-Range':'bytes */'+stat.size}).end();return;}
      headers['Content-Range']='bytes '+first+'-'+last+'/'+stat.size;
    }
    headers['Content-Length']=last-first+1;
    res.writeHead(req.headers.range?206:200,headers);
    if(req.method==='HEAD'||!stat.size){res.end();return;}
    const s=fs.createReadStream(file,{start:first,end:last});res.on('close',()=>s.destroy());s.on('error',()=>res.destroy());s.pipe(res);
  });
}).listen(Number(process.env.MAKER_PORT||18653),'127.0.0.1');
