// Offline portal snapshot validation; no external dependencies or network.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const html=fs.readFileSync(path.join(root,'docs/project-portal.html'),'utf8');
const match=html.match(/<script type="application\/json" id="snapshot">([\s\S]*?)<\/script>/);
if(!match) throw Error('Missing embedded snapshot');
const d=JSON.parse(match[1]), ids=new Set(), groups=new Set();
const statuses=new Set(['documented_verified','implemented','beta','partial','planned','unverified','in_progress','blocked','regression']);
if(d.registry.schema_version!==1||!Array.isArray(d.registry.groups)||!d.registry.groups.length) throw Error('Invalid registry');
for(const g of d.registry.groups){if(!g.id||groups.has(g.id)||!g.name||!g.features?.length)throw Error('Invalid group');groups.add(g.id);for(const f of g.features){if(!f.id||ids.has(f.id)||!f.id.startsWith(g.id+'-')||!statuses.has(f.status)||!f.name||!f.source||!f.acceptance||!Array.isArray(f.runtime_evidence))throw Error('Invalid feature '+f.id);ids.add(f.id)}}
const issueIds=new Set();
for(const i of d.issues){if(!Number.isInteger(i.n)||issueIds.has(i.n)||!i.title||i.url!== 'https://github.com/Neguchads/cdos-nintendods-recomp/issues/'+i.n)throw Error('Invalid issue');issueIds.add(i.n)}
for(const p of d.phases){if(!p.title||!p.gate||!p.tasks?.length||p.issues.some(n=>!issueIds.has(n)))throw Error('Invalid roadmap phase '+p.title)}
const qaIds=new Set();for(const q of d.qa){if(q.length!==3||qaIds.has(q[0])||q.some(x=>!x))throw Error('Invalid QA row');qaIds.add(q[0])}
if(!/^[a-f0-9]{40}$/.test(d.source.commit)||!/^[a-f0-9]{40}$/.test(d.source.blob)||!/^\d{4}-\d{2}-\d{2}$/.test(d.source.date))throw Error('Invalid source metadata');
const js=html.match(/<script>\n([\s\S]*?)<\/script>/);if(!js)throw Error('Missing portal script');new Function(js[1]); // parse only
const anchors=[...html.matchAll(/<a href="#([^"]+)"/g)].map(m=>m[1]);for(const id of anchors)if(!html.includes('id="'+id+'"'))throw Error('Broken anchor '+id);
if(process.argv.length>2){const canonical=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));if(JSON.stringify(canonical)!==JSON.stringify(d.registry))throw Error('Registry snapshot differs; regenerate from reviewed source')}
const all=d.registry.groups.flatMap(g=>g.features),pct=n=>Math.round(100*n/all.length);
console.log(JSON.stringify({requirements:ids.size,groups:groups.size,issues:issueIds.size,qa:qaIds.size,implementation:pct(all.filter(f=>['documented_verified','implemented','beta'].includes(f.status)).length),documented:pct(all.filter(f=>f.status==='documented_verified').length),evidence:pct(all.filter(f=>f.runtime_evidence.length).length)},null,2));
