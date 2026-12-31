/* node shot.cjs s 1,5,9 (stills) or node shot.cjs f part parts frames */
const {chromium}=require('/opt/node22/lib/node_modules/playwright'),fs=require('fs'),O=process.env.OUT||'/tmp/w/hf';
(async()=>{const a=process.argv.slice(2),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--force-color-profile=srgb']}),p=await b.newPage({viewport:{width:1200,height:900}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',e=>e.type()=='error'&&console.log(e.text()));
await p.goto('http://localhost:8124/index.html');await p.evaluate(()=>window.ready);
if(a[0]=='s'){for(const t of a[1].split(',')){await p.evaluate(t=>frame(t),+t);await p.screenshot({path:`${O}/s${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:90})}}
else{const[k,n,N]=a.slice(1).map(Number),T0=Date.now();for(let i=k;i<N;i+=n){const o=`${O}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(o))continue;await p.evaluate(t=>frame(t),i/30);const f=await p.screenshot({type:'jpeg',quality:97});fs.writeFileSync(o+'.t',f);fs.renameSync(o+'.t',o)}console.log('done',k,(Date.now()-T0)/1000)}
await b.close()})()
