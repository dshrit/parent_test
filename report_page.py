"""Builds the self-contained HTML result page (no server, no internet needed)."""
import json
import os

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robot Maze Result</title>
<style>
:root{--bg:#fff;--fg:#1a1a1a;--muted:#6b6b66;--card:#f4f4f1;--line:#d9d9d2;--wall:#2b2b2b;
--floor:#fff;--pass:#1b7f3b;--fail:#c0392b;--dot:#e6a700;--exit:#9bd8b3;--robot:#d6336c;--hl:#fff3c4}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--muted:#a0a09a;--card:#232321;
--line:#3a3a36;--wall:#000;--floor:#2c2c2a;--pass:#4cc76f;--fail:#ff7b6b;--exit:#2e6b47;--hl:#4a4020}}
*{box-sizing:border-box}
body{margin:0;padding:24px;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:0 auto}
.banner{border-radius:12px;padding:16px 20px;background:var(--card);border-left:8px solid var(--fail)}
.banner.pass{border-color:var(--pass)}
.banner h1{margin:0;font-size:1.6rem}
.banner.pass h1{color:var(--pass)}.banner.fail h1{color:var(--fail)}
.banner p{margin:4px 0 0}
.stats{color:var(--muted);font-size:.9rem;margin-top:6px}
.cols{display:flex;flex-wrap:wrap;gap:24px;margin-top:24px;align-items:flex-start}
#board{position:relative;flex:none;border:2px solid var(--line);border-radius:6px;overflow:hidden}
.cell{position:absolute;width:var(--s);height:var(--s)}
.wall{background:var(--wall)}.floor{background:var(--floor);border:1px solid var(--line)}
.exit{background:var(--exit);border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700}
.dot{position:absolute;width:calc(var(--s)*.3);height:calc(var(--s)*.3);border-radius:50%;background:var(--dot);
transform:translate(calc(var(--s)*.35),calc(var(--s)*.35))}
#robot{position:absolute;width:var(--s);height:var(--s);display:flex;align-items:center;justify-content:center;
transition:left .22s linear,top .22s linear;color:var(--robot);font-size:calc(var(--s)*.7)}
#robot span{display:block;transition:transform .3s ease}
#robot.holding span::after{content:"";position:absolute;width:30%;height:30%;border-radius:50%;background:var(--dot);
top:34%;left:35%;border:2px solid var(--bg)}
#crash{position:absolute;width:var(--s);height:var(--s);display:none;align-items:center;justify-content:center;
color:var(--fail);font-size:calc(var(--s)*.8);font-weight:700}
.side{flex:1;min-width:260px}
.ctrl button{font:inherit;padding:6px 14px;margin-right:6px;border-radius:8px;border:1px solid var(--line);
background:var(--card);color:var(--fg);cursor:pointer}
.ctrl button:hover{border-color:var(--fg)}
ol{list-style:none;margin:14px 0 0;padding:0;max-height:440px;overflow:auto;border:1px solid var(--line);border-radius:8px}
li{padding:5px 12px;cursor:pointer;display:flex;gap:10px;border-bottom:1px solid var(--line);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.92rem}
li:last-child{border:0}
li .n{color:var(--muted);width:2ch;text-align:right}
li.cur{background:var(--hl)}
li.bad{color:var(--fail);font-weight:600}
li small{display:block;font-family:system-ui,sans-serif;font-weight:400;color:var(--fail)}
.legend{margin-top:12px;color:var(--muted);font-size:.85rem}
</style></head><body><main>
<div id="banner" class="banner"><h1 id="verdict"></h1><p id="reason"></p><div class="stats" id="stats"></div></div>
<div class="cols">
  <div><div id="board"></div>
    <div class="legend">Green = exit &nbsp;·&nbsp; Yellow dot = item &nbsp;·&nbsp; Arrow = robot (points the way it faces)</div></div>
  <div class="side">
    <div class="ctrl"><button id="play">Pause</button><button id="step">Step</button><button id="reset">Restart</button></div>
    <ol id="cmds"></ol>
  </div>
</div></main>
<script>
const D = __DATA__;
const S = 36, rows = D.maze.length, cols = D.maze[0].length;
const board = document.getElementById("board");
board.style.cssText = `--s:${S}px;width:${cols*S+4}px;height:${rows*S+4}px`;
const place = (el,r,c)=>{el.style.left=c*S+"px";el.style.top=r*S+"px"};
D.maze.forEach((row,r)=>[...row].forEach((ch,c)=>{
  const d=document.createElement("div");
  d.className="cell "+(ch==="#"?"wall":ch==="E"?"exit":"floor");
  if(ch==="E")d.textContent="EXIT"; place(d,r,c); board.appendChild(d);}));
const dotEl=document.createElement("div");dotEl.className="dot";place(dotEl,...D.dot);board.appendChild(dotEl);
const crashEl=document.createElement("div");crashEl.id="crash";crashEl.textContent="✖";board.appendChild(crashEl);
const robot=document.createElement("div");robot.id="robot";robot.innerHTML="<span>▲</span>";board.appendChild(robot);

const banner=document.getElementById("banner");
banner.classList.add(D.passed?"pass":"fail");
document.getElementById("verdict").textContent=D.passed?"PASS":"FAIL";
document.getElementById("reason").textContent=D.reason;
document.getElementById("stats").textContent=`Commands used: ${D.commands_used} of ${D.max_commands}  ·  Script: ${D.name}`;

const DIRS=[[-1,0],[0,1],[1,0],[0,-1]], ANG={N:0,E:90,S:180,W:270};
let r=D.start[0],c=D.start[1],ang=ANG[D.start_heading],holding=false;
const frames=[{r,c,ang,holding,cmd:-1,crash:null}];
D.log.forEach((e,i)=>{
  if(e.cmd==="turn"&&e.ok)ang+=e.arg;
  if(e.cmd==="pick_up"&&e.ok)holding=true;
  if(e.cmd==="move"){
    const [dr,dc]=DIRS[(((ang%360)+360)%360)/90];
    const n=Math.abs(e.row-r)+Math.abs(e.col-c);
    for(let k=0;k<n;k++){r+=dr;c+=dc;frames.push({r,c,ang,holding,cmd:i,crash:null});}
    if(!e.ok&&e.msg.includes("hit a wall")){frames.push({r,c,ang,holding,cmd:i,crash:[r+dr,c+dc]});return;}
    if(n>0)return;
  }
  frames.push({r,c,ang,holding,cmd:i,crash:null});
});

const list=document.getElementById("cmds");
const label=e=>e.cmd+"("+(e.arg===null?"":e.arg)+")";
const items=D.log.map((e,i)=>{
  const li=document.createElement("li");if(!e.ok)li.classList.add("bad");
  li.innerHTML=`<span class="n">${i+1}</span><span>${label(e)}${e.ok?"":"<small></small>"}</span>`;
  if(!e.ok)li.querySelector("small").textContent=e.msg;
  li.onclick=()=>{pause();show(frames.findLastIndex(f=>f.cmd===i));};
  list.appendChild(li);return li;});
if(!items.length){list.outerHTML='<p class="legend">No commands were run.</p>';}

let idx=0,timer=null;
function show(i){
  idx=i;const f=frames[i];
  place(robot,f.r,f.c);robot.firstChild.style.transform=`rotate(${f.ang}deg)`;
  robot.classList.toggle("holding",f.holding);
  dotEl.style.display=f.holding?"none":"block";
  if(f.crash){place(crashEl,...f.crash);crashEl.style.display="flex";}else crashEl.style.display="none";
  items.forEach((li,k)=>li.classList.toggle("cur",k===f.cmd));
  const cur=items[f.cmd];if(cur)cur.scrollIntoView({block:"nearest"});
}
const btn=document.getElementById("play");
function pause(){clearInterval(timer);timer=null;btn.textContent="Play";}
function play(){if(idx>=frames.length-1)show(0);btn.textContent="Pause";
  timer=setInterval(()=>{if(idx>=frames.length-1)return pause();show(idx+1);},320);}
btn.onclick=()=>timer?pause():play();
document.getElementById("step").onclick=()=>{pause();if(idx<frames.length-1)show(idx+1);};
document.getElementById("reset").onclick=()=>{pause();show(0);play();};
show(0);setTimeout(play,500);
</script></body></html>
"""


def write(res, name, settings, out_dir):
    data = dict(res, name=name, **settings)
    blob = json.dumps(data).replace("</", "<\\/")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(PAGE.replace("__DATA__", blob))
    with open(os.path.join(out_dir, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return path