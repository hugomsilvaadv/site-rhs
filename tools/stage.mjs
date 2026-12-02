// Stage only public website files; never publish studio docs, tests, Git metadata or tools.
import {access,cp,mkdir,rm,readdir,readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.join(root,'public');
const siteConfig=JSON.parse(await readFile(path.join(root,'site.config.json'),'utf8'));
const supplied=process.env.PUBLIC_SITE_ORIGIN || siteConfig.productionOrigin || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? 'https://'+process.env.VERCEL_PROJECT_PRODUCTION_URL : '');
let origin='';
if(supplied){
 const url=new URL(supplied);
 if(url.protocol!=='https:' || url.pathname!=='/' || url.search || url.hash || url.username || url.password || url.hostname==='localhost' || url.hostname==='127.0.0.1')throw new Error('PUBLIC_SITE_ORIGIN must be a verified HTTPS origin without a path, query or credentials.');
 origin=url.origin;
}
if(!origin && process.env.VERCEL_ENV==='production')throw new Error('Production needs PUBLIC_SITE_ORIGIN or Vercel-provided VERCEL_PROJECT_PRODUCTION_URL; do not guess the official domain.');
// From assets/product/ and assets/hero/, only the files the two pages reference are published (RHS-069): the
// captures the page does not use and the back-office placeholders stay in the repository, out of the deploy.
// Every referenced file is checked before public/ is touched: a missing one stops the staging and leaves the
// last staged site as it was, instead of publishing a page with a broken image.
const IMAGE_DIRS=['product','hero'];
// The published routes are the ones the root page links with hreflang (tools/render.py decides them, RHS-079); the
// privacy pages join only while "privacyPage" is on in site.config.json, off until the owner reviews the drafts.
const rootHtml=await readFile(path.join(root,'index.html'),'utf8');
const routes=[...new Set([...rootHtml.matchAll(/<link rel="alternate" hreflang="(?!x-default)[^"]+" href="(\/[^"]*)"/g)].map(m=>m[1]))];
if(!routes.includes('/'))throw new Error('The root page lists no published route; render the pages again.');
const pageFile=route=>route==='/'?'index.html':route.slice(1)+'index.html';
const privacy=siteConfig.privacyPage===true;
const pageRoutes=routes.flatMap(route=>[route,...(privacy?[route+'privacy/']:[])]);
for(const route of pageRoutes)try{await access(path.join(root,pageFile(route)));}catch{throw new Error('Page missing for '+route+'; render the pages again. public/ was not changed.');}
const referenced=new Set();
for(const route of pageRoutes)for(const m of (await readFile(path.join(root,pageFile(route)),'utf8')).matchAll(/\/?assets\/(product|hero)\/([A-Za-z0-9._-]+)/g))referenced.add(m[1]+'/'+m[2]);
const missing=[];
for(const ref of [...referenced].sort())try{await access(path.join(root,'assets',ref));}catch{missing.push('assets/'+ref);}
if(missing.length)throw new Error('Referenced images missing: '+missing.join(', ')+'. Restore them or render the pages again; public/ was not changed.');
await rm(output,{recursive:true,force:true});
await mkdir(output,{recursive:true});
for(const route of pageRoutes){const rel=pageFile(route);await mkdir(path.dirname(path.join(output,rel)),{recursive:true});await cp(path.join(root,rel),path.join(output,rel));}
for(const name of ['site.css','site.js','robots.txt'])await cp(path.join(root,name),path.join(output,name));
await mkdir(path.join(output,'assets'),{recursive:true});
// A registered "Screenshot pending" placeholder (tools/capture/placeholders.json) is never published: the page
// never shows one, and the back-office capture plan keeps them only for its own future captures.
const placeholders=JSON.parse(await readFile(path.join(root,'tools/capture/placeholders.json'),'utf8')).files;
const placeholder=async rel=>placeholders[rel]!==undefined&&createHash('sha256').update(await readFile(path.join(root,rel))).digest('hex')===placeholders[rel];
for(const name of await readdir(path.join(root,'assets'))){
 if(name.endsWith('-fragment.html')||IMAGE_DIRS.includes(name))continue;
 await cp(path.join(root,'assets',name),path.join(output,'assets',name),{recursive:true});
}
for(const ref of [...referenced].sort()){
 await mkdir(path.dirname(path.join(output,'assets',ref)),{recursive:true});
 await cp(path.join(root,'assets',ref),path.join(output,'assets',ref));
}
for(const rel of Object.keys(placeholders))if(await placeholder(rel))await rm(path.join(output,rel),{force:true});
// After the deliberate hero swap (tools/capture/hero.json), the three concept dashboards are no longer published:
// they show content the website must not depict (multi-account, devices, IP addresses, crypto).
let hero={};try{hero=JSON.parse(await readFile(path.join(root,'tools/capture/hero.json'),'utf8'));}catch{}
if(hero.active)for(const name of ['dashboard-1.webp','dashboard-2.webp','dashboard-3.webp'])await rm(path.join(output,'assets',name),{force:true});
console.log('Staged public website only in public/, with the '+referenced.size+' product and hero images the pages reference. No studio documents or build tools included.');

if(origin){
 for(const route of pageRoutes){
  const rel=pageFile(route);
  const file=path.join(output,rel); let html=await readFile(file,'utf8');
  html=html.replace(/(<link rel="(?:canonical|alternate)"[^>]*href=")(\/[^"]*)"/g,(_,before,route)=>before+origin+route+'"');
  html=html.replace('property="og:image" content="/assets/','property="og:image" content="'+origin+'/assets/').replace('name="twitter:image" content="/assets/','name="twitter:image" content="'+origin+'/assets/');
  html=html.replace('</head>','<meta property="og:url" content="'+origin+route+'"></head>');
  await writeFile(file,html);
 }
 const xmlEscape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const urls=pageRoutes.map(p=>'<url><loc>'+xmlEscape(origin+p)+'</loc></url>').join('');
 await writeFile(path.join(output,'sitemap.xml'),'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>');
 await writeFile(path.join(output,'robots.txt'),'User-agent: *\nAllow: /\nSitemap: '+origin+'/sitemap.xml\n');
 console.log('Generated absolute canonical/hreflang/OG metadata and sitemap from configured origin.');
}else console.log('Local staging only: official origin unverified; sitemap and absolute metadata await deployment configuration.');
