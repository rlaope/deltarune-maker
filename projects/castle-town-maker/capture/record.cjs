/* Film a normal, real-time browser session. No game-clock or drawing calls. */
const fs = require('node:fs');
const path = require('node:path');
const { performance } = require('node:perf_hooks');
const { chromium } = require('playwright');
const mode = 'desktop';
const screenScale = 1.5;
const root=path.resolve(__dirname,'..'), folder=path.join(root,'out',mode);
const viewport = {width:1518,height:828};
const duration=58;
const request='Oh! I like this spot, Kris.';
const reply='Kris. I have legs, you know.';
const ralseiPreset='.palette-sprite[data-sprite="ralsei"]';
fs.mkdirSync(folder,{recursive:true});
const delay=ms=>new Promise(resolve=>setTimeout(resolve,Math.max(0,ms)));
async function run(){
 const browser=await chromium.launch({headless:true,args:[`--force-device-scale-factor=${screenScale}`,'--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try {
  const page=await browser.newPage({viewport,deviceScaleFactor:screenScale});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  page.on('response', response => {
    if (response.status() >= 400 && new URL(response.url()).pathname.startsWith('/assets/')) {
      errors.push(`${response.status()} ${response.url()}`);
    }
  });
  const port = process.env.MAKER_PORT || 18653;
  await page.goto(process.env.MAKER_URL||`http://127.0.0.1:${port}/?starter=1`,{waitUntil:'networkidle'});
  await page.waitForFunction(()=>window.MakerEditor && window.MakerGame && !document.querySelector('#playtest-button').disabled);
  const desktop=await page.locator('#desktop').boundingBox();
  if(!desktop.width||await page.evaluate(()=>MakerEditor.captureMode))throw Error('Expected ordinary live editor.');
  await page.evaluate(()=>{
    const mark=document.createElement('div');
    mark.style.cssText='position:fixed;inset:0 auto auto 0;pointer-events:none;width:16px;height:22px;z-index:2147483647;color:white;line-height:0';
    mark.innerHTML='<svg width="16" height="22" viewBox="0 0 16 22" aria-hidden="true"><path d="M1 1v17l4-4 3 7 3-1-3-7h7z" stroke="#10121a" stroke-width="1.5" fill="#fff"/></svg>';
    const place=()=>{const d=[...document.querySelectorAll('dialog[open]')].at(-1);const parent=d||document.body;if(mark.parentNode!==parent)parent.append(mark);};
    let pt=[70,70];place();
    function move(e){pt=[e.clientX,e.clientY];mark.style.visibility='visible';mark.style.transform='translate('+pt[0]+'px,'+pt[1]+'px)';}
    document.addEventListener('pointermove',move,true);
    document.addEventListener('pointerdown',move,true);
    document.addEventListener('keydown',e=>{if(document.querySelector('#playtest-window').open)mark.style.visibility='hidden';},true);
    new MutationObserver(place).observe(document.body,{subtree:true,attributes:true,attributeFilter:['open']});
    window.recordingCues=[];
    const epoch=()=>performance.timeOrigin+performance.now();
    document.addEventListener('click',e=>{if(e.isTrusted)window.recordingCues.push({kind:'click',stamp:epoch()});},true);
    let presetPointer;
    document.addEventListener('pointerdown',e=>{
      if (!e.isTrusted || e.button !== 0 || !e.target.closest('.palette-sprite[data-sprite="ralsei"]')) return;
      presetPointer=e.pointerId;
      window.recordingCues.push({kind:'sprite-pickup',character:'ralsei',stamp:epoch()});
    },true);
    document.addEventListener('pointerup',e=>{
      if (!e.isTrusted || e.pointerId !== presetPointer) return;
      presetPointer=undefined;
      const bounds=document.querySelector('#map-canvas').getBoundingClientRect();
      const x=Math.floor((e.clientX-bounds.left)*MakerGame.cols/bounds.width);
      const y=Math.floor((e.clientY-bounds.top)*MakerGame.rows/bounds.height);
      window.recordingCues.push({kind:'sprite-drop',character:'ralsei',x,y,stamp:epoch()});
    },true);
    document.addEventListener('pointercancel',e=>{if(e.pointerId===presetPointer)presetPointer=undefined;},true);
    MakerGame.onAudioEvent(e=>window.recordingCues.push({...e,stamp:epoch()}));
    new MutationObserver(()=>window.recordingCues.push({kind:document.querySelector('#playtest-window').open?'play':'stop',stamp:epoch()})).observe(document.querySelector('#playtest-window'),{attributes:true,attributeFilter:['open']});
  });
  let point={x:viewport.width*.64,y:viewport.height*.58};
  await page.mouse.move(point.x,point.y);
  const cdp=await page.context().newCDPSession(page);
  const frameWidth = viewport.width * screenScale;
  const frameHeight = viewport.height * screenScale;
  let frames=[],serial=0, previousImage, unexpectedSize;
  cdp.on('Page.screencastFrame',msg=>{
    const receivedAt = performance.now();
    void cdp.send('Page.screencastFrameAck',{sessionId:msg.sessionId}).catch(()=>{});
    const pixels=Buffer.from(msg.data,'base64');
    const width = pixels.readUInt32BE(16), height = pixels.readUInt32BE(20);
    if (width !== frameWidth || height !== frameHeight) {
      unexpectedSize = `${width}×${height}`;
      return;
    }
    if(previousImage && previousImage.equals(pixels)) return;
    const name=String(serial++).padStart(5,'0')+'.png';
    fs.writeFileSync(path.join(folder,name),pixels);
    previousImage=pixels;
    frames.push({file:name,receivedAt});
  });
  await cdp.send('Page.startScreencast',{format:'png',maxWidth:frameWidth,maxHeight:frameHeight,everyNthFrame:1});
  for(let i=0;!frames.length && !unexpectedSize && i<100;i++)await delay(20);
  if (unexpectedSize) throw Error(`Screencast produced ${unexpectedSize}, expected ${frameWidth}×${frameHeight}.`);
  if(!frames.length)throw Error('Screencast not available.');
  const epoch=await page.evaluate(()=>performance.timeOrigin+performance.now());
  const began=performance.now(), until=t=>delay(began+t*1000-performance.now());
  async function go(target,ms=380){
    let end;
    if(typeof target==='string'){
      const rect=await page.locator(target).boundingBox();
      if(!rect)throw Error('Hidden control '+target);
      end={x:rect.x+rect.width*.47,y:rect.y+rect.height*.50};
    }else end=await page.evaluate(p=>MakerEditor.tileClient(p.x,p.y),target);
    const start=point,n=Math.max(2,Math.round(ms/30)),startAt=performance.now();
    for(let i=1;i<=n;i++){
      const q=i/n, u=q*q*(3-2*q);
      await delay(startAt+q*ms-performance.now());
      await page.mouse.move(start.x+(end.x-start.x)*u,start.y+(end.y-start.y)*u);
    }
    point=end;
  }
  async function click(at,target,double=false){
    await until(at);await go(target);
    if(typeof target==='string'&&!await page.evaluate(({p,s})=>!!document.elementFromPoint(p.x,p.y)?.closest(s),{p:point,s:target}))throw Error('Obstructed control: '+target);
    if(typeof target!=='string' && !double) await delay(480);
    if(double)await page.mouse.dblclick(point.x,point.y,{delay:65});else await page.mouse.click(point.x,point.y,{delay:75});
  }
  async function type(at,line,replace=false){
    await until(at);
    const input=page.locator('#message-input');await input.focus();
    if(replace){await input.press('ControlOrMeta+a');await delay(220);}
    for(const [i,ch] of [...line].entries()){
      await page.keyboard.type(ch);
      await delay(ch===' '?82:[53,66,45,61,72][i%5]);
    }
    if(await input.inputValue()!==line)throw Error('Text did not match actual field.');
  }
  async function tap(at,key){
    await until(at);await page.keyboard.down(key);await delay(140);await page.keyboard.up(key);
  }
  async function verifySpeech(who,line){
    const state=await page.evaluate(()=>MakerGame.state());
    const clean=s=>s.replace(/\s+/g,' ').trim();
    if(state.dialogue?.speaker!==who||clean(state.dialogue.visible)!==line)throw Error('Unexpected speech: '+JSON.stringify(state));
  }
  async function saved(person,line){const model=await page.evaluate(()=>MakerEditor.snapshot());if(!model.events.some(e=>e.character===person&&e.dialogue===line))throw Error('Edit not committed');}
  async function drag(at, from, to, ms) {
    await until(at);
    await go(from, 550);
    await page.mouse.down();
    await delay(250);
    await go(to, ms);
    await delay(380);
    await page.mouse.up();
  }
  const stages = [];
  async function verifyStage(label) {
    const measurements = await page.evaluate(() => {
      const windows = [...document.querySelectorAll('#desktop,dialog[open]')];
      return windows.map(element => {
        const r=element.getBoundingClientRect();
        return {id:element.id, left:r.left, right:r.right, top:r.top, bottom:r.bottom};
      });
    });
    for(const rect of measurements) {
      if(rect.left < 99 || rect.right > 1419 || rect.top < 8 || rect.bottom > 820)
        throw Error(label+' window overlaps the edge of the Shorts frame: '+JSON.stringify(rect));
    }
    stages.push({label,windows:measurements});
  }
  async function verifyPosition(character, x, y) {
    const model = await page.evaluate(() => MakerEditor.snapshot());
    const matches=model.events.filter(event=>event.character===character);
    if (matches.length!==1 || matches[0].x!==x || matches[0].y!==y) {
      throw Error('Expected one '+character+' at '+x+','+y+': '+JSON.stringify(matches));
    }
  }
  async function verifyRalseiAbsent(stage) {
    if (await page.evaluate(()=>MakerEditor.snapshot().events.some(event=>event.character==='ralsei'))) {
      throw Error('Ralsei exists '+stage+' the palette drop');
    }
  }
  async function placeRalsei(at) {
    await until(at);
    await go(ralseiPreset, 550);
    await delay(580);
    const onPalette=await page.evaluate(({point,selector})=>!!document.elementFromPoint(point.x,point.y)?.closest(selector),
      {point,selector:ralseiPreset});
    if (!onPalette) throw Error('Ralsei preset is obstructed.');
    await verifyRalseiAbsent('before');
    await page.mouse.down();
    await delay(250);
    await go({x:4,y:4}, 2250);
    if (await page.locator('#map-canvas').getAttribute('data-event-dragging') !== 'true') {
      throw Error('Ralsei drag preview did not activate.');
    }
    await verifyRalseiAbsent('during');
    await verifyStage('Ralsei palette preview');
    await delay(550);
    await page.mouse.up();
    await verifyPosition('ralsei',4,4);
    await saved('ralsei',request);
  }
  await verifyRalseiAbsent('at the start, before');
  await verifyPosition('susie', 9, 6);
  await verifyStage('editor');
  await click(0.85, '#terrain-palette [data-tile="grass-trim"]');
  await drag(2.25, {x:1,y:7}, {x:4,y:7}, 2450);
  const painted=await page.evaluate(()=>MakerEditor.snapshot().layers[0]);
  if(![1,2,3,4].every(x=>painted.some(c=>c.x===x && c.y===7 && c.tile==='grass-trim')))throw Error('Incomplete terrain stroke');
  await click(6.90, '#tool-events');
  await placeRalsei(8.05);
  await drag(13.05, {x:9,y:6}, {x:8,y:4}, 2300);
  await verifyPosition('susie', 8, 4);
  await click(18.25, {x:8,y:4}, true);
  await click(20.25, '#command-show-text', true);
  await verifyStage('event and message windows');
  await type(22.25, reply, true);
  await click(26.45, '#message-ok');
  await click(27.65, '#command-battle-susie');
  if (!(await page.locator('#command-rows').innerText()).includes('Susie')) throw Error('Missing battle row');
  await verifyStage('Susie battle command');
  await click(29.75, '#event-ok');
  await saved('susie', reply);
  await click(31.35, '#save-button');
  await click(33.35, '#playtest-button');
  await verifyStage('playtest');
  const playWindow = await page.evaluate(() => {
    const dialog = document.querySelector('#playtest-window');
    const canvas = document.querySelector('#playtest-canvas');
    const rect = canvas.getBoundingClientRect();
    const shell = dialog.getBoundingClientRect();
    return {nativeWidth:canvas.width, nativeHeight:canvas.height, width:rect.width, height:rect.height,
      top:shell.top, bottom:innerHeight-shell.bottom, background:getComputedStyle(document.documentElement).backgroundImage};
  });
  if (playWindow.nativeWidth !== 384 || playWindow.nativeHeight !== 216 ||
      Math.abs(playWindow.width/playWindow.height - 16/9) > .01 ||
      playWindow.top < 24 || playWindow.bottom < 24) {
    throw Error('Unexpected playtest geometry: ' + JSON.stringify(playWindow));
  }
  await tap(35.35,'ArrowLeft'); await tap(35.83,'ArrowLeft'); await tap(36.57,'ArrowUp');
  await tap(37.95,'z'); await until(40.55); await verifySpeech('ralsei',request);
  await tap(42.50,'z');
  await tap(43.35,'ArrowDown');
  for(let i=0;i<4;i++) await tap(44.1+i*.52,'ArrowRight');
  await tap(46.70,'ArrowUp');
  await tap(48.35,'z'); await until(51.90); await verifySpeech('susie',reply);
  await tap(53.55,'z');
  await until(56.0);
  await verifyStage('Susie battle');
  const battle=await page.evaluate(()=>MakerGame.state().battle);
  if (battle?.enemy!=='susie' || battle.phase!=='encounter' || !await page.locator('#playtest-window').isVisible())
    throw Error('Expected a live Susie encounter: '+JSON.stringify(battle));
  const arena = await page.locator('#playtest-battle-canvas').evaluate(canvas => ({
    width: canvas.width, height: canvas.height, opacity: getComputedStyle(canvas).opacity,
  }));
  if (arena.width !== 640 || arena.height !== 480 || arena.opacity !== '1') {
    throw Error('Unexpected settled battle canvas: ' + JSON.stringify(arena));
  }
  await until(duration);
  await cdp.send('Page.stopScreencast');await delay(160);
  if (unexpectedSize) throw Error(`Screencast changed to ${unexpectedSize}.`);
  const result=await page.evaluate(()=>({events:window.recordingCues,model:MakerEditor.snapshot()}));
  if(result.events.filter(e=>['battle-intro','battle-music','stop'].includes(e.kind)).map(e=>e.kind).join(',')!=='battle-intro,battle-music')
    throw Error('Expected one battle intro, one music start and no return');
  const intro = result.events.find(event => event.kind === 'battle-intro');
  const music = result.events.find(event => event.kind === 'battle-music');
  const readySounds = result.events.filter(event => event.kind === 'battle-sfx');
  if (readySounds.map(event => event.key).join(',') !== 'snd_impact,snd_weaponpull_fast'
    || readySounds.some(event => Math.abs(event.time - intro.time - 10 / 30) > 1e-6)
    || Math.abs(music.time - intro.time - .8) > 1e-6) {
    throw Error('Unexpected battle audio timing: ' + JSON.stringify({ intro, readySounds, music }));
  }
  if(errors.length)throw Error(errors.join('\n'));
  if(result.events.filter(e=>e.kind==='line-open').map(e=>e.speaker).join(',')!=='ralsei,susie')throw Error('Expected two dialogue events');
  const placement=result.events.filter(event=>event.kind==='sprite-pickup'||event.kind==='sprite-drop');
  if (placement.length!==2 || placement[0].kind!=='sprite-pickup' || placement[1].kind!=='sprite-drop' ||
      placement[1].stamp<=placement[0].stamp || placement[1].x!==4 || placement[1].y!==4) {
    throw Error('Unexpected Ralsei placement input: '+JSON.stringify(placement));
  }
  // CDP screenshot wall timestamps can jump. Place received frames on the
  // same monotonic clock that schedules the live controls and anchor them at the take epoch.
  const presentationFrames = frames.map(({file,receivedAt}) => ({file,stamp:epoch + (receivedAt - began)}));
  fs.writeFileSync(path.join(folder,'take.json'),JSON.stringify({epoch,duration,viewport,screenScale,stages,playWindow,frames:presentationFrames,placement,...result}));
  console.log('Ralsei placement',placement.map(event=>[event.kind,(event.stamp-epoch)/1000]));
  console.log(mode,frames.length,'frames captured', result.events.filter(e=>e.kind==='line-open').map(e=>[e.speaker,(e.stamp-epoch)/1000]));
 }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
