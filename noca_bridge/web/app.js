"use strict";
const $ = id => document.getElementById(id);
const paths = {
  grid: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  pulse: "M2 12h5l3-9 4 18 3-9h5",
  history: "M3 4v6h6 M3 10a9 9 0 1 1 2 8 M12 7v5l3 2",
  moon: "M21 14a9.2 9.2 0 0 1-11-11 9.2 9.2 0 1 0 11 11Z",
  sun: "M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5 M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0",
  refresh: "M21 4v6h-6M3 20v-6h6 M21 10a9 9 0 0 0-16-3M3 14a9 9 0 0 0 16 3",
  monitor: "M4 4h16q2 0 2 2v9q0 2-2 2H4q-2 0-2-2V6q0-2 2-2Z M12 17v4m-4 0h8",
  screen: "M4 4h16q2 0 2 2v9q0 2-2 2H4q-2 0-2-2V6q0-2 2-2Z M12 17v4m-4 0h8",
  devices: "M10 17H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v7M7 21h4M9 17v4 M13 11l8 5-3 1 2 4-2 1-2-4-2 2z",
  expand:"M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5",
  shrink:"M9 4v5H4m16 0h-5V4M4 15h5v5m6 0v-5h5",
  resolution:"M3 8V4h5m8 0h5v4m0 8v4h-5M8 20H3v-4M7 8h10v8H7z",
  clock:"M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 0 1 19 0 M12 6.5V12l3.7 2",
  reconnect:"M4 5v5h5M4 10a8.5 8.5 0 1 1 0 5",
  sliders:"M3 6h3m4 0h11M3 12h11m4 0h3M3 18h4m4 0h10 M10 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0M18 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0 M11 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  plug:"M14 4l-3 3 6 6 3-3M15 5l3-3m1 7 3-3M3 21l5-5M4 12l8 8m-7-7 4-4 6 6-4 4",
  stop:"M6 5H18Q19 5 19 6V18Q19 19 18 19H6Q5 19 5 18V6Q5 5 6 5Z",
  mouse:"M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0z M12 6v4",
  keyboard:"M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2 M6 9h.1M10 9h.1M14 9h.1M18 9h.1M6 12h.1M10 12h.1M14 12h.1M18 12h.1M9 15h6",
  test:"M10 18H5q-2 0-2-2V5q0-2 2-2h14q2 0 2 2v7 M3 8h18M6 5.5h.1m3 0h.1 M12 12l8.8 3.5-3.7 1.4-1.4 4Z M17 17l4 4",
  play:"M6 4Q6 2.5 7.5 3.5l13 8q1 .5 0 1l-13 8Q6 21.5 6 20z",
  lock:"M6 10h12q2 0 2 2v7q0 2-2 2H6q-2 0-2-2v-7q0-2 2-2z M7 10V7a5 5 0 1 1 10 0v3M12 14v3",
  copy:"M9 8h10q2 0 2 2v9q0 2-2 2H9q-2 0-2-2v-9q0-2 2-2 M4 16q-1 0-1-2V5q0-2 2-2h9q2 0 2 2",
  ok:"M21.6 12a9.6 9.6 0 1 1-19.2 0 9.6 9.6 0 1 1 19.2 0 M7.6 12l3 3 5.8-6",
  error:"M21.6 12a9.6 9.6 0 1 1-19.2 0 9.6 9.6 0 1 1 19.2 0 M12 7v6m0 3v.3",
  info:"M21.6 12a9.6 9.6 0 1 1-19.2 0 9.6 9.6 0 1 1 19.2 0 M12 11v5m0-9v.3",
};
function icon(el, name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
  for (const [k,v] of Object.entries({viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",
        "stroke-width":"1.8","stroke-linecap":"round","stroke-linejoin":"round","aria-hidden":"true"}))
    svg.setAttribute(k,v);
  const path = document.createElementNS(svg.namespaceURI,"path");
  path.setAttribute("d",paths[name]);
  svg.append(path);
  el.replaceChildren(svg);
}
document.querySelectorAll("[data-icon]").forEach(e=>icon(e,e.dataset.icon));

function paint() {
  const c=$("wave"), w=c.clientWidth, h=c.clientHeight;
  if (!w || !h) return;
  const d=Math.min(devicePixelRatio,2);
  c.width=w*d; c.height=h*d;
  const g=c.getContext("2d");
  g.scale(d,d);
  const fade=g.createLinearGradient(0,0,w,0);
  ["#4c6cfa","#387bff","#348afa","#467aff","#45d6f4"].forEach((v,i)=>fade.addColorStop(i/4,v));
  g.strokeStyle=fade;
  const pi=Math.PI;
  for (let i=0;i<98;i++) {
    const t=i/97;
    g.globalAlpha=.07+.59*Math.pow(Math.sin(t*pi),1.5);
    g.lineWidth=0.85;
    g.beginPath();
    for(let n=0;n<=360;n++){
      const x=n/360;
      const y=0.908+0.18*(t-.5) + (0.10+0.16*t)*Math.sin(x*6.2-1.9+t*1.85)
        -0.38*Math.exp(-(((x-1.04+t*.062)/.214)**2)) + .067*Math.sin(10*x+t*3);
      g.lineTo(x*w,y*h);
    }
    g.stroke();
  }
  for (let k=0;k<36;k++){
    g.globalAlpha=.13+.16*Math.sin(k*pi/36);
    g.beginPath();
    g.moveTo(-10,h*(.59+k*.011));
    g.bezierCurveTo(.27*w,.91*h,.51*w,(1.13-k*.009)*h,1.06*w,h*(.44+k*.009));
    g.stroke();
  }
}
new ResizeObserver(paint).observe($("canvas"));
const pages={control:"Desktop control",diagnostics:"Diagnostics",activity:"Activity"};
function route(){
  const selected=Object.hasOwn(pages,location.hash.slice(1))?location.hash.slice(1):"control";
  for(const key of Object.keys(pages)){
    $(key).hidden=key!==selected;
    const a=document.querySelector('nav a[href="#'+key+'"]');
    if (key===selected) a.setAttribute("aria-current","page"); else a.removeAttribute("aria-current");
  }
  $("title").textContent=pages[selected];
  document.title="NOCA Bridge · "+pages[selected];
  scrollTo(0,0);
}
addEventListener("hashchange",route);
route();

const tab=Array.from(crypto.getRandomValues(new Uint8Array(24)),n=>n.toString(16).padStart(2,"0")).join("");
$("address").textContent=location.host;
let state={}, busy=false, checking=false, lastSequence=0, previewURL="", toastTimer, online=false;
let previousEvents="", previousSetup="";
function toast(text) {
  $("notice").textContent=text;
  $("notice").hidden=false;
  clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>$("notice").hidden=true,3300);
}
function switchTheme(dark){
  document.documentElement.classList.toggle("dark",dark);
  const label=dark?"Use light theme":"Use dark theme";
  $("theme").setAttribute("aria-label",label);
  $("theme").title=label;
  icon($("theme").querySelector("i"),dark?"sun":"moon");
}
switchTheme(localStorage.getItem("theme")!=="light");
$("theme").onclick=()=>{
  switchTheme(!document.documentElement.classList.contains("dark"));
  localStorage.setItem("theme",document.documentElement.classList.contains("dark")?"dark":"light");
};
async function api(cmd){
  const reply=await fetch("/api/"+cmd,{method:"POST",headers:{"Content-Type":"application/json","X-Bridge-Tab":tab},
                                        body:"{}",cache:"no-store",signal:AbortSignal.timeout(5000)});
  if(!reply.ok)throw Error((await reply.json()).error || "Unable to access the local bridge.");
  return cmd==="frame"?reply.blob():reply.json();
}
function node(tag, text, kind){
  const el=document.createElement(tag);
  el.textContent=text;
  if(kind)el.className=kind;
  return el;
}
function showEvents(events) {
  for(const [target,items] of [[$("recent"),events.slice(0,3)],[$("events"),events]]){
    target.replaceChildren(...items.map(evt=>{
      const row=node("li",""), symbol=node("i","",evt.kind);
      icon(symbol,evt.kind);
      row.append(symbol,node("span",evt.label),node("time",evt.time));
      return row;
    }));
  }
}
function readable(value){
  if (typeof value==="boolean") return value?"Available":"Unavailable";
  if(value==="unknown"||value==="other"||value==="none")return "Unknown";
  if(typeof value==="string")return value.charAt(0).toUpperCase()+value.slice(1);
  return value??"—";
}
function setup(data){
  if (!data.session) return;
  $("system").replaceChildren(...[data.distro,data.desktop,data.session,data.compositor].filter(
    v=>v&&v!=="unknown"&&v!=="other").map(v=>node("span",readable(v))));
  $("next").textContent=data.next;
  $("install").textContent=data.install;
  const groups={
    "Desktop":{distro:"Distribution",desktop:"Desktop",session:"Session",compositor:"Compositor",backend:"Backend"},
    "Sharing":{screen_cast:"ScreenCast portal",remote_desktop:"RemoteDesktop portal",monitor:"Monitor source",
      pointer_offered:"Mouse offered",keyboard_offered:"Keyboard offered",embedded_cursor:"Embedded cursor"},
    "Bridge dependencies":{pipewire_plugin:"PipeWire plug-in",pillow:"Pillow",qt:"Qt 6",controller:"Controller import",Xvfb:"Xvfb"},
    "Agent prerequisites":{noca:"NOCA CLI",docker:"Docker CLI",cosign:"Cosign"}
  };
  const groupsShown=[];
  for(const [name,items] of Object.entries(groups)){
    const dl=node("dl","");
    dl.append(node("dt",name));
    for(const [key,label] of Object.entries(items)){
      let value=readable(data[key]);
      if(["screen_cast","remote_desktop"].includes(key))value=data[key]?"Version "+data[key]:"Unavailable";
      const dd=node("dd","");
      dd.append(node("span",label),node("b",value,data[key]===true?"ok":""));
      dl.append(dd);
    }
    groupsShown.push(dl);
  }
  $("report").replaceChildren(...groupsShown);
}
function dropFrame(){
  $("frame").hidden=true;
  $("frame").removeAttribute("src");
  if(previewURL)URL.revokeObjectURL(previewURL);
  previewURL="";
  lastSequence=0;
}
function show(data){
  state=data;
  const {phase,job,owner,grants:g,setup:info}=data;
  const active=phase==="live", sharing=["capture","devices","kde-form"].includes(job);
  const others=sharing&&!owner;
  const ready=online&&!busy&&!job;
  $("server").classList.toggle("down",!online);
  $("local").textContent=online?"Local server":"Offline";
  $("check").disabled=!ready;
  $("check").lastChild.textContent=job==="check"?"Checking…":"Check setup";
  $("connect").disabled=!ready;
  $("mode").disabled=!ready;
  $("center").disabled=busy||!online;
  if(!active||!owner)disarm();
  $("center").hidden=!(owner&&active&&g.mouse&&job==="devices");
  $("stop").disabled=!sharing||!owner||phase==="stopping"||!online;
  $("reconnect").disabled=!online||busy||!!job;
  $("reconnect").hidden=!data.requested;
  $("test").disabled=!ready;
  $("kdeForm").disabled=!ready;
  $("kdeTask").hidden=info.desktop!=="KDE" || info.session!=="wayland";
  $("formHint").textContent=job==="kde-form" ?
    "Approve one monitor in KDE. Keep your hands off the mouse and keyboard until sharing stops." :
    "Leave the FormSmarts registration demo selected in Brave. Show the Brave icon on the KDE panel. Five fictional entries, no submission.";
  $("test").querySelector("span").textContent=phase==="testing"?"Testing…":data.lastTest?"Run again":"Run test";
  $("connect").querySelector("span").textContent=phase==="asking"?"Connecting…":active?"Connected":"Connect";
  const captions={running:"KDE input",asking:"Choose a monitor",live:"Sharing",stopping:"Stopping",checking:"Checking setup"};
  $("flag").className="flag "+phase;
  $("phase").textContent=online?(captions[phase]||"Disconnected"):"Offline";
  $("resolution").textContent=g.width?g.width+" × "+g.height:"— × —";
  $("duration").textContent=new Date(data.elapsed*1000).toISOString().slice(11,19);
  for(const [id,grant] of [["screenGrant",active&&owner],["pointerGrant",g.mouse],["keyGrant",g.keyboard]]){
    $(id).textContent=others?"—":grant?"On":"Off";
    $(id).classList.toggle("yes",!!grant);
  }
  const test=data.lastTest;
  $("testHint").textContent=phase==="testing"?"Verifying one click and the text “noca” in a private X11 window…":
    test?test.message:"NOCA clicks once and types “noca” on a separate virtual desktop.";
  $("testHint").className=phase==="testing"||!test?"":test.passed?"ok":"error";
  let [title,hint]={
    running:["Using the KDE cursor","Stop from this tab or the system sharing indicator."],
    asking:["Waiting for approval","Select one monitor in the desktop sharing dialog."],
    stopping:["Stopping sharing","Closing the desktop session…"],
    testing:["Private test running","Your desktop stays separate from this test."],
    live:["Loading preview","Waiting for an approved frame…"]
  }[phase]||["No monitor connected","Connect to choose a monitor for preview."];
  if (others) [title,hint]=["Sharing in another tab","Only the tab that connected can see this preview."];
  if (!online) [title,hint]=["Bridge offline","Start the local server and refresh this page."];
  $("screenTitle").textContent=title;
  $("screenHint").textContent=hint;
  if(!active||!owner||!online)dropFrame();
  $("empty").hidden=!!previewURL;
  $("version").textContent="NOCA Bridge v"+data.version;
  const alert=$("alert");
  alert.hidden=phase!=="error"&&online;
  if(!alert.hidden){
    const link=node("a","Open diagnostics");
    link.href="#diagnostics";
    alert.replaceChildren(node("span",online?data.result:"Lost the local server connection."),link);
  }
  if(previousSetup!==JSON.stringify(info)){
    setup(info);
    previousSetup=JSON.stringify(info);
  }
  if(previousEvents!==JSON.stringify(data.events)){
    showEvents(data.events);
    previousEvents=JSON.stringify(data.events);
  }
}
let timer;
async function poll(){
  if(checking)return;
  clearTimeout(timer);
  checking=true;
  try {
    const data=await api("status");
    online=true;
    show(data);
    if(data.sequence&&data.sequence!==lastSequence&&!document.hidden&&!$("control").hidden){
      const image=await api("frame").catch(()=>null);
      if(!image){dropFrame();$("empty").hidden=false;return;}
      if(!busy&&state.owner&&state.phase==="live"){
        const old=previewURL;
        previewURL=URL.createObjectURL(image);
        $("frame").src=previewURL;
        $("frame").hidden=false;
        $("empty").hidden=true;
        if(old)URL.revokeObjectURL(old);
        lastSequence=data.sequence;
      }
    }
  }catch(err){
    if(state.setup){
      online=false;
      show({...state,job:null,owner:false,phase:"idle",grants:{},sequence:0,elapsed:0});
    }
  }finally{
    checking=false;
    timer=setTimeout(poll,state.job?400:1750);
  }
}
async function action(cmd){
  if(busy)return;
  busy=true;
  $("connect").disabled=$("test").disabled=$("check").disabled=true;
  if(cmd==="stop"){
    dropFrame();
    $("empty").hidden=false;
    $("screenTitle").textContent="Stopping sharing";
  }
  try{
    await api(cmd);
    if(cmd==="check")toast("Checking desktop setup…");
  }catch(error){toast(error.message)}
  finally{busy=false;poll()}
}
$("connect").onclick=$("reconnect").onclick=()=>action(document.querySelector("input:checked").value);
$("stop").onclick=()=>action("stop");
let armedUntil=0;
function disarm(){
  armedUntil=0;
  $("center").textContent="Move cursor to center once";
}
$("center").onclick=()=>{
  if(!state.owner || state.phase!=="live" || !state.grants.mouse)return;
  if(performance.now()<armedUntil){
    disarm();
    $("center").disabled=true;
    action("center");
    return;
  }
  armedUntil=performance.now()+6000;
  $("center").textContent="Confirm one move and stop sharing";
  setTimeout(()=>{if(performance.now()>=armedUntil)disarm()},6050);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)disarm()});
$("check").onclick=()=>action("check");
$("test").onclick=()=>action("private");
$("kdeForm").onclick=()=>{
  if (!busy && !state.job && confirm("Use your real KDE pointer and keyboard to click Brave and fill only five blank FormSmarts demo fields? No submission. Keep the monitor clear until sharing stops.")){
    action("kde-form");
  }
};
$("copy").onclick=async()=>{
  try{
    await navigator.clipboard.writeText(JSON.stringify(state.setup,null,2));
    toast("Diagnostics copied");
  }catch{
    const area=node("textarea",JSON.stringify(state.setup,null,2));
    $("report").prepend(area);area.select();
    toast("Select and copy the report");
  }
};
$("expand").onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen();
    else await $("monitor").requestFullscreen();
  }catch{toast("Full screen is unavailable in this browser.")}
};
document.addEventListener("fullscreenchange",()=>{
  const full=!!document.fullscreenElement;
  icon($("expand").firstElementChild,full?"shrink":"expand");
  $("expand").title=full?"Exit full screen":"Expand preview";
  $("expand").setAttribute("aria-label",$("expand").title);
});
poll();


// Drop the in-memory preview before the browser can put this page into its back/forward cache.
addEventListener("pagehide",()=>{
  dropFrame();
  if(state.owner && ["capture","devices","kde-form"].includes(state.job)){
    fetch("/api/stop", {method:"POST", headers:{"Content-Type":"application/json","X-Bridge-Tab":tab},
                         body:"{}",keepalive:true}).catch(()=>{});
  }
});
addEventListener("pageshow",()=>poll());
