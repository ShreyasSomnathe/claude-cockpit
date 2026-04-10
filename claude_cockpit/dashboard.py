"""HTTP dashboard for claude-cockpit.

Zero runtime deps. Serves a single HTML page + /api/sessions JSON endpoint.
The HTML is the particle-field / 3D-tilt UI, wired to core.discover_sessions()
or demo.snapshots() under --demo.
"""

from __future__ import annotations

import argparse
import json
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Callable, List

from . import demo as demo_mod
from .core import SessionSnapshot, discover_sessions


def _api_payload(source: Callable[[], List[SessionSnapshot]]) -> bytes:
    snaps = source()
    return json.dumps([s.to_json() for s in snaps]).encode("utf-8")


def make_handler(source: Callable[[], List[SessionSnapshot]]) -> type:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            if self.path == "/api/sessions":
                body = _api_payload(source)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                body = HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        def log_message(self, format, *args):  # noqa: A002
            pass

    return Handler


def run(args: argparse.Namespace) -> None:
    if args.demo:
        def src() -> List[SessionSnapshot]:
            return demo_mod.snapshots(time.monotonic() % 30 / 30)
    else:
        def src() -> List[SessionSnapshot]:
            return discover_sessions()

    handler = make_handler(src)
    server = HTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://localhost:{args.port}"
    print(f"  claude-cockpit")
    print(f"  {url}")
    print(f"  Ctrl+C to stop\n")
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")
        server.server_close()


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>claude-cockpit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=JetBrains+Mono:wght@300;400;500;600&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#08080c;color:#a1a1a1;font-family:'Manrope',sans-serif;min-height:100vh;overflow-x:hidden}
canvas#particles{position:fixed;inset:0;z-index:0;pointer-events:none}
.shell{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:40px 32px}
.hdr{display:flex;justify-content:space-between;align-items:center;margin-bottom:36px}
.hdr-left{display:flex;align-items:baseline;gap:16px}
.hdr h1{font-family:'Instrument Serif',serif;font-size:28px;font-weight:400;color:#f0f0f5;font-style:italic}
.hdr-live{display:flex;align-items:center;gap:7px;font-size:11px;color:#555;font-weight:500}
.pulse{width:7px;height:7px;border-radius:50%;background:var(--zc,#22c55e);position:relative}
.pulse::after{content:'';position:absolute;inset:0;border-radius:50%;background:inherit;animation:ping 2s cubic-bezier(0,.5,.5,1) infinite}
@keyframes ping{0%{transform:scale(1);opacity:.5}100%{transform:scale(3);opacity:0}}
.hdr-clock{font-family:'JetBrains Mono',monospace;font-size:12px;color:#444;font-variant-numeric:tabular-nums}
.kpi{display:flex;background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.05);
  border-radius:16px;backdrop-filter:blur(24px);overflow:hidden;margin-bottom:28px}
.kpi-item{flex:1;padding:22px 28px;position:relative}
.kpi-item+.kpi-item::before{content:'';position:absolute;left:0;top:16px;bottom:16px;width:1px;background:rgba(255,255,255,.06)}
.kv{font-family:'JetBrains Mono',monospace;font-size:28px;font-weight:500;color:#f0f0f5;line-height:1;
  letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.kl{font-size:11px;color:#555;margin-top:7px;font-weight:500;letter-spacing:.02em}
.panels{display:flex;flex-direction:column;gap:12px}
.panel{display:flex;align-items:stretch;background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.05);
  border-radius:16px;backdrop-filter:blur(24px);overflow:hidden;transform-style:preserve-3d;
  transition:transform .15s ease-out,border-color .4s,box-shadow .4s;position:relative;cursor:default}
.panel:hover{border-color:rgba(255,255,255,.1)}
.panel::after{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.03),transparent 50%);
  opacity:0;transition:opacity .3s}
.panel:hover::after{opacity:1}
.panel::before{content:'';position:absolute;top:0;left:24px;right:24px;height:1px;z-index:2;transition:background .5s}
.panel.z-green::before{background:linear-gradient(90deg,transparent,rgba(34,197,94,.35),transparent)}
.panel.z-yellow::before{background:linear-gradient(90deg,transparent,rgba(234,179,8,.35),transparent)}
.panel.z-orange::before{background:linear-gradient(90deg,transparent,rgba(249,115,22,.4),transparent)}
.panel.z-red::before{background:linear-gradient(90deg,transparent,rgba(239,68,68,.5),transparent)}
.p-left{width:25%;padding:24px 28px;display:flex;flex-direction:column;justify-content:center;
  border-right:1px solid rgba(255,255,255,.04);flex-shrink:0}
.p-center{flex:1;padding:24px 28px;display:flex;flex-direction:column;justify-content:center;gap:14px}
.p-right{width:25%;padding:24px 28px;display:flex;flex-direction:column;justify-content:center;
  border-left:1px solid rgba(255,255,255,.04);flex-shrink:0}
.ctx-bar-wrap{position:relative;height:8px;background:rgba(255,255,255,.04);border-radius:6px;overflow:visible}
.ctx-bar-fill{height:100%;border-radius:6px;transition:width 1.2s cubic-bezier(.16,1,.3,1),background .5s;position:relative}
.z-green .ctx-bar-fill{background:linear-gradient(90deg,rgba(34,197,94,.6),#22c55e)}
.z-yellow .ctx-bar-fill{background:linear-gradient(90deg,rgba(234,179,8,.6),#eab308)}
.z-orange .ctx-bar-fill{background:linear-gradient(90deg,rgba(249,115,22,.6),#f97316)}
.z-red .ctx-bar-fill{background:linear-gradient(90deg,rgba(239,68,68,.6),#ef4444)}
.ctx-marker{position:absolute;top:-3px;bottom:-3px;width:1px;pointer-events:none}
.ctx-m40{left:40%;background:rgba(234,179,8,.25)}.ctx-m65{left:65%;background:rgba(249,115,22,.25)}.ctx-m80{left:80%;background:rgba(239,68,68,.3)}
.ctx-marker-lbl{position:absolute;top:-16px;transform:translateX(-50%);font-family:'JetBrains Mono',monospace;
  font-size:8px;color:#333;font-variant-numeric:tabular-nums}
.tok-bar{display:flex;height:5px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.03)}
.tok-bar>div{min-width:0;transition:width 1s cubic-bezier(.16,1,.3,1)}
.tb-in{background:#6366f1}.tb-out{background:#a855f7}.tb-cr{background:#06b6d4}.tb-cw{background:#ec4899}
.p-center-meta{font-size:11px;color:#444;display:flex;gap:16px}
.p-center-meta span{display:flex;align-items:center;gap:4px}
.p-pct{font-family:'JetBrains Mono',monospace;font-size:48px;font-weight:600;color:#f0f0f5;
  line-height:1;letter-spacing:-.04em;font-variant-numeric:tabular-nums;transition:color .5s}
.p-pct-unit{font-size:20px;font-weight:300;color:#555}
.p-ctx{font-family:'JetBrains Mono',monospace;font-size:12px;color:#555;margin-top:8px;font-variant-numeric:tabular-nums}
.p-meta{font-size:11px;color:#444;margin-top:6px}
.p-badge{display:inline-flex;align-items:center;gap:6px;margin-top:12px;padding:4px 12px;border-radius:20px;
  font-size:10px;font-weight:600;letter-spacing:.5px;transition:all .4s}
.z-green .p-badge{background:rgba(34,197,94,.1);color:#22c55e}
.z-yellow .p-badge{background:rgba(234,179,8,.1);color:#eab308}
.z-orange .p-badge{background:rgba(249,115,22,.1);color:#f97316}
.z-red .p-badge{background:rgba(239,68,68,.12);color:#ef4444}
.z-red .p-pct{color:#ef4444}
.bdot{width:6px;height:6px;border-radius:50%;transition:background .4s}
.z-green .bdot{background:#22c55e}.z-yellow .bdot{background:#eab308}
.z-orange .bdot{background:#f97316}.z-red .bdot{background:#ef4444;animation:blink 1s infinite}
@keyframes blink{50%{opacity:.3}}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:10px 20px}
.st-row{display:flex;justify-content:space-between;align-items:center}
.st-l{display:flex;align-items:center;gap:6px;font-size:11px;color:#555}
.st-d{width:6px;height:3px;border-radius:2px;flex-shrink:0}
.st-v{font-family:'JetBrains Mono',monospace;font-size:12px;color:#a1a1a1;font-variant-numeric:tabular-nums}
.foot{display:flex;justify-content:center;gap:20px;margin-top:28px;padding-top:20px;
  border-top:1px solid rgba(255,255,255,.05);flex-wrap:wrap}
.fl{display:flex;align-items:center;gap:5px;font-size:11px;color:#444}
.fl-d{width:8px;height:3px;border-radius:2px}
.fl-sep{width:1px;height:12px;background:rgba(255,255,255,.06)}
@keyframes rise{from{opacity:0;transform:translateY(20px) scale(.98)}to{opacity:1;transform:none}}
.panel[data-new]{animation:rise .5s cubic-bezier(.16,1,.3,1) both}
.empty{text-align:center;padding:80px;color:#444;font-size:14px;font-family:'Instrument Serif',serif;font-style:italic}
@media(max-width:800px){
  .shell{padding:24px 16px}
  .hdr{flex-direction:column;gap:8px;align-items:flex-start}
  .kpi{flex-wrap:wrap}.kpi-item{flex:1 1 45%;min-width:140px}
  .panel{flex-direction:column}
  .p-left,.p-right{width:100%;border:none;border-bottom:1px solid rgba(255,255,255,.04)}
  .p-center{min-height:80px}
}
</style></head><body>
<canvas id="particles"></canvas>
<div class="shell">
  <div class="hdr">
    <div class="hdr-left">
      <h1>claude-cockpit</h1>
      <div class="hdr-live"><div class="pulse" id="pulse-dot"></div><span id="clock">connecting</span></div>
    </div>
    <div class="hdr-clock" id="clock2"></div>
  </div>
  <div class="kpi">
    <div class="kpi-item"><div class="kv" id="k-n">-</div><div class="kl">Active Sessions</div></div>
    <div class="kpi-item"><div class="kv" id="k-bw">-</div><div class="kl">Bandwidth</div></div>
    <div class="kpi-item"><div class="kv" id="k-pk">-</div><div class="kl">Peak Context</div></div>
    <div class="kpi-item"><div class="kv" id="k-tr">-</div><div class="kl">Turns</div></div>
  </div>
  <div class="panels" id="panels"></div>
  <div class="foot">
    <div class="fl"><div class="fl-d" style="background:#6366f1"></div>Input</div>
    <div class="fl"><div class="fl-d" style="background:#a855f7"></div>Output</div>
    <div class="fl"><div class="fl-d" style="background:#06b6d4"></div>Cache Read</div>
    <div class="fl"><div class="fl-d" style="background:#ec4899"></div>Cache Write</div>
    <div class="fl-sep"></div>
    <div class="fl"><div class="fl-d" style="background:#22c55e"></div>&lt;40%</div>
    <div class="fl"><div class="fl-d" style="background:#eab308"></div>40-65%</div>
    <div class="fl"><div class="fl-d" style="background:#f97316"></div>65-80%</div>
    <div class="fl"><div class="fl-d" style="background:#ef4444"></div>80%+</div>
  </div>
</div>
<script>
/* PARTICLE FLOW FIELD */
const PC=document.getElementById('particles'),PX=PC.getContext('2d');
let PW,PH,pts=[];
const ZONE_CFG={green:{col:'34,197,94',spd:1,alpha:.12},yellow:{col:'234,179,8',spd:1.8,alpha:.14},
  orange:{col:'249,115,22',spd:2.8,alpha:.18},red:{col:'239,68,68',spd:4,alpha:.22}};
let curZone='green';
function pResize(){PW=PC.width=innerWidth;PH=PC.height=innerHeight;pts=[];
  for(let i=0;i<150;i++)pts.push({x:Math.random()*PW,y:Math.random()*PH,r:Math.random()*1.8+.6,
    vx:-(Math.random()*1.5+.5),phase:Math.random()*Math.PI*2,amp:Math.random()*40+10,freq:Math.random()*.003+.001})}
pResize();addEventListener('resize',pResize);
let pT=0;
function pDraw(){
  const z=ZONE_CFG[curZone];
  PX.fillStyle=`rgba(8,8,12,${0.12})`;PX.fillRect(0,0,PW,PH);
  for(const p of pts){
    p.x+=p.vx*z.spd;
    p.y+=Math.sin(pT*0.02+p.phase)*0.5;
    if(p.x<-10)p.x=PW+10;
    PX.beginPath();PX.arc(p.x,p.y+Math.sin(p.x*p.freq+pT*.01)*p.amp,p.r,0,Math.PI*2);
    PX.fillStyle=`rgba(${z.col},${z.alpha+p.r*.03})`;PX.fill();
  }
  pT++;requestAnimationFrame(pDraw);
}
pDraw();

/* NUMBER COUNTERS */
const anims=new Map();
function ease(t){return t===1?1:1-Math.pow(2,-10*t)}
function tweenNum(el,end,dur=900,fmtFn=null){
  const key=el;
  if(anims.has(key)){const p=anims.get(key);if(p.end===end)return;p.cancel=true}
  const start=parseFloat(el.dataset.raw||el.textContent)||0;
  const state={end,cancel:false};anims.set(key,state);
  const t0=performance.now();
  (function tick(now){
    if(state.cancel)return;
    const p=Math.min((now-t0)/dur,1),v=start+(end-start)*ease(p);
    el.dataset.raw=v;
    el.textContent=fmtFn?fmtFn(v):(end>=1000?Math.round(v).toLocaleString():+v.toFixed(1));
    if(p<1)requestAnimationFrame(tick);
  })(t0);
}
const fmt=n=>n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e3?Math.round(n/1e3)+'k':String(Math.round(n));
const ageFromIso=iso=>{const d=new Date(iso);const s=(Date.now()-d.getTime())/1000;
  const h=Math.floor(s/3600),m=Math.floor((s%3600)/60);return h?`${h}h ${m}m`:`${m}m`};

/* CENTER SECTION BARS */
function updateCenter(el,s){
  el.querySelector('.ctx-bar-fill').style.width=Math.min(s.context_pct*100,100)+'%';
  const tot=s.input_tokens+s.output_tokens+s.cache_read_tokens+s.cache_creation_tokens||1;
  el.querySelector('.tb-in').style.width=(s.input_tokens/tot*100)+'%';
  el.querySelector('.tb-out').style.width=(s.output_tokens/tot*100)+'%';
  el.querySelector('.tb-cr').style.width=(s.cache_read_tokens/tot*100)+'%';
  el.querySelector('.tb-cw').style.width=(s.cache_creation_tokens/tot*100)+'%';
  el.querySelector('.cm-model').textContent=s.model;
  el.querySelector('.cm-sid').textContent=s.session_id.slice(0,12);
}

/* 3D TILT */
function attachTilt(panel){
  panel.addEventListener('mousemove',e=>{
    const r=panel.getBoundingClientRect();
    const mx=(e.clientX-r.left)/r.width,my=(e.clientY-r.top)/r.height;
    const rx=(my-.5)*-8,ry=(mx-.5)*8;
    panel.style.transform=`perspective(800px) rotateX(${rx}deg) rotateY(${ry}deg)`;
    panel.style.setProperty('--mx',(mx*100)+'%');
    panel.style.setProperty('--my',(my*100)+'%');
  });
  panel.addEventListener('mouseleave',()=>{
    panel.style.transition='transform .4s ease';
    panel.style.transform='perspective(800px) rotateX(0) rotateY(0)';
    setTimeout(()=>panel.style.transition='transform .15s ease-out',400);
  });
}

/* DOM RECONCILIATION */
const panels=document.getElementById('panels');
const zl=z=>({green:'Nominal',yellow:'Elevated',orange:'Critical',red:'Danger'})[z]||'';

function updatePanel(el,s){
  const z='z-'+s.zone;
  if(!el.classList.contains(z)){el.className='panel '+z}
  tweenNum(el.querySelector('.p-pct-n'),s.context_pct*100,900,v=>v.toFixed(1));
  el.querySelector('.p-ctx').textContent=fmt(s.latest_context)+' / '+fmt(s.max_context);
  el.querySelector('.p-meta').textContent='PID '+s.pid+' \u00b7 '+s.turns+' turns \u00b7 '+ageFromIso(s.started_at);
  el.querySelector('.zone-lbl').textContent=zl(s.zone);
  const vs=el.querySelectorAll('.st-v');
  tweenNum(vs[0],s.input_tokens,900,fmt);tweenNum(vs[1],s.output_tokens,900,fmt);
  tweenNum(vs[2],s.cache_read_tokens,900,fmt);tweenNum(vs[3],s.cache_creation_tokens,900,fmt);
  updateCenter(el,s);
}

function mkPanel(s){
  const el=document.createElement('div');
  el.className='panel z-'+s.zone;el.dataset.pid=s.pid;el.dataset.new='';
  el.innerHTML=`<div class="p-left">
      <div class="p-pct"><span class="p-pct-n" data-raw="0">0</span><span class="p-pct-unit">%</span></div>
      <div class="p-ctx">${fmt(s.latest_context)} / ${fmt(s.max_context)}</div>
      <div class="p-meta">PID ${s.pid} \u00b7 ${s.turns} turns \u00b7 ${ageFromIso(s.started_at)}</div>
      <div class="p-badge"><span class="bdot"></span><span class="zone-lbl">${zl(s.zone)}</span></div>
    </div>
    <div class="p-center">
      <div class="ctx-bar-wrap">
        <div class="ctx-bar-fill" style="width:0%"></div>
        <div class="ctx-marker ctx-m40"><span class="ctx-marker-lbl">40</span></div>
        <div class="ctx-marker ctx-m65"><span class="ctx-marker-lbl">65</span></div>
        <div class="ctx-marker ctx-m80"><span class="ctx-marker-lbl">80</span></div>
      </div>
      <div class="tok-bar">
        <div class="tb-in"></div><div class="tb-out"></div><div class="tb-cr"></div><div class="tb-cw"></div>
      </div>
      <div class="p-center-meta">
        <span class="cm-model">${s.model}</span>
        <span style="color:#333">\u00b7</span>
        <span class="cm-sid" style="color:#333">${s.session_id.slice(0,12)}</span>
      </div>
    </div>
    <div class="p-right"><div class="stats">
      <div class="st-row"><span class="st-l"><span class="st-d" style="background:#6366f1"></span>In</span><span class="st-v" data-raw="0">0</span></div>
      <div class="st-row"><span class="st-l"><span class="st-d" style="background:#a855f7"></span>Out</span><span class="st-v" data-raw="0">0</span></div>
      <div class="st-row"><span class="st-l"><span class="st-d" style="background:#06b6d4"></span>CR</span><span class="st-v" data-raw="0">0</span></div>
      <div class="st-row"><span class="st-l"><span class="st-d" style="background:#ec4899"></span>CW</span><span class="st-v" data-raw="0">0</span></div>
    </div></div>`;
  attachTilt(el);
  requestAnimationFrame(()=>requestAnimationFrame(()=>{updatePanel(el,s);delete el.dataset.new}));
  return el;
}

function sync(sessions){
  tweenNum(document.getElementById('k-n'),sessions.length,900,v=>String(Math.round(v)));
  document.getElementById('k-bw').textContent=fmt(sessions.reduce((a,s)=>a+s.total_tokens,0));
  document.getElementById('k-pk').textContent=sessions.length?(sessions[0].context_pct*100).toFixed(1)+'%':'-';
  tweenNum(document.getElementById('k-tr'),sessions.reduce((a,s)=>a+s.turns,0),900,v=>String(Math.round(v)));
  if(sessions.length)curZone=sessions[0].zone;
  document.getElementById('pulse-dot').style.setProperty('--zc',
    ({green:'#22c55e',yellow:'#eab308',orange:'#f97316',red:'#ef4444'})[curZone]);
  if(!sessions.length){
    if(!panels.querySelector('.empty'))panels.innerHTML='<div class="empty">No active sessions</div>';
    return;
  }
  const pids=new Set(sessions.map(s=>String(s.pid)));
  const existing=new Map();
  panels.querySelectorAll('.panel[data-pid]').forEach(p=>existing.set(p.dataset.pid,p));
  existing.forEach((el,pid)=>{
    if(!pids.has(pid)){
      el.style.transition='opacity .3s,transform .3s';el.style.opacity='0';el.style.transform='scale(.97)';
      setTimeout(()=>el.remove(),350);
    }
  });
  const emp=panels.querySelector('.empty');if(emp)emp.remove();
  sessions.forEach((s,i)=>{
    const k=String(s.pid);
    if(existing.has(k)){updatePanel(existing.get(k),s)}
    else{const el=mkPanel(s);el.style.animationDelay=i*80+'ms';panels.appendChild(el)}
  });
  sessions.forEach((s,i)=>{
    const el=panels.querySelector(`[data-pid="${s.pid}"]`);
    if(el&&el!==panels.children[i])panels.insertBefore(el,panels.children[i]);
  });
}

async function tick(){
  try{
    const r=await fetch('/api/sessions');sync(await r.json());
    const t=new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit',second:'2-digit'});
    document.getElementById('clock').textContent='live';
    document.getElementById('clock2').textContent=t;
  }catch(e){document.getElementById('clock').textContent='reconnecting'}}
tick();setInterval(tick,3000);
</script></body></html>"""
