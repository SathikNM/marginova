// node film.cjs FROM TO STEP OUTDIR : saves frames of the status film (30 a second). Serve the repository on port 8123 first.
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');
(async()=>{const [from,to,step,out]=[+process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
const b=await chromium.launch({executablePath:process.env.CHROME,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8123/_build/robot/status/status.html?poster=1');await p.waitForFunction('window.robotReady');
for(let i=from;i<to;i+=step){await p.evaluate(s=>film(s),i/30);await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}await b.close()})()
