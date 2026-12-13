"use strict";
const $ = id=>document.getElementById(id);
const locales = {
 en: {
  kicker:"Open benchmark  /  dictation editing", title:"What changes after you speak?",
  lede:"Compare how small models clean up transcripts, follow corrections and leave good sentences alone. Inspect every edit, including the mistakes.",
  ranking:"Results", tabs:["Core","Portuguese","English","Mixed","German"],
  counts:["systems","texts","families","Open development set","Separate track"],
  columns:["System","Edit distance","Exact","Reviews","Silent flags","Median ms"],
  explain:"Lower distance is better. Exact counts full matches. Silent flags are automatic checks triggered without a review request. They can miss real mistakes or flag correct edits. Timings cover text editing on one Mac.",
  look:"Inspect an example", prev:"Previous example", next:"Next example", example:["Input","Reference","Output"], review:"Review requested",pass:"No review",must:"Review expected",source:"System details",
  how:"How to read the scores",method:"Each system sees the same synthetic transcripts. We compare its output with the closest accepted reference, divide the character edit distance by the length of that reference and average across texts. The interval below each example compares the selected system with copying the input, resampling scenario families.",
  limit:"The core set includes Brazilian Portuguese, English and mixed messages. German has its own test set. Some edits were developed after inspecting public examples. These results measure text editing only. They do not establish speech accuracy, safety or a world ranking.",
  protocol:"Read the protocol",data:"Download results",delta:"Difference from copying · 95% interval",error:"Unable to load data. Reload the page.",units:"pp",
  models: {identity:"Copy input","dizfio-d":"DizFIO D (experimental, EN)","all-edits":"All admissible edits","all-edits-b":"All edits + percent rule",native:"Nexos native"}
 },
 pt: {
  kicker:"Avaliação aberta  /  edição de ditado",title:"O que muda depois que você fala?",
  lede:"Compare como modelos pequenos limpam transcrições, aplicam correções e preservam frases que já estavam boas. Confira cada edição, inclusive os erros.",
  ranking:"Resultados",tabs:["Principal","Português","Inglês","Misto","Alemão"],
  counts:["sistemas","textos","famílias","Conjunto aberto de desenvolvimento","Avaliação separada"],
  columns:["Sistema","Distância de edição","Exatos","Revisões","Alertas sem revisão","Mediana em ms"],
  explain:"Quanto menor a distância, melhor. Exatos conta textos idênticos à referência. Alertas indicam possíveis erros que o sistema deixou passar sem pedir revisão. Essa verificação automática também pode errar. Os tempos medem a edição em um Mac.",
  look:"Confira um exemplo",prev:"Exemplo anterior",next:"Próximo exemplo",example:["Entrada","Referência","Saída"],review:"Pediu revisão",pass:"Sem revisão",must:"Exige revisão",source:"Detalhes do sistema",
  how:"Como ler os resultados",method:"Todos os sistemas recebem as mesmas transcrições sintéticas. Para cada texto, medimos quantos caracteres precisam mudar para chegar à referência aceita mais próxima, dividimos pelo tamanho da referência e calculamos a média. O intervalo abaixo do exemplo compara o sistema à cópia da entrada por reamostragem de famílias de cenários.",
  limit:"O conjunto principal inclui português brasileiro, inglês e mensagens mistas. Avaliamos o alemão à parte. Alguns ajustes foram desenvolvidos após inspecionar exemplos públicos. A avaliação mede apenas edição de texto. Ela não atesta precisão de voz, segurança ou posição em um ranking mundial.",
  protocol:"Ler o protocolo",data:"Baixar resultados",delta:"Diferença para a cópia · intervalo de 95%",error:"Não foi possível carregar os dados. Recarregue a página.",units:"p.p.",
  models:{identity:"Copiar entrada","dizfio-d":"DizFIO D (experimental, inglês)","all-edits":"Todas as edições válidas","all-edits-b":"Edições + regra de porcentagem",native:"Nexos nativo"}
 },
 de: {
  kicker:"Offener Test  /  Diktatbearbeitung",title:"Was ändert sich nach dem Diktat?",
  lede:"Wie bereinigen kleine Modelle Transkripte? Übernehmen sie Korrekturen und lassen sie gute Sätze unverändert? Hier lässt sich jede Änderung prüfen.",
  ranking:"Ergebnisse",tabs:["Kernset","Portugiesisch","Englisch","Gemischt","Deutsch"],
  counts:["Systeme","Texte","Szenariofamilien","Offener Entwicklungssatz","Separater Test"],
  columns:["System","Editierdistanz","Exakt","Prüfungen","Stille Warnungen","Median in ms"],
  explain:"Eine kleinere Distanz ist besser. Exakt zählt vollständige Treffer. Stille Warnungen sind mögliche Fehler, bei denen das System keine Prüfung angefordert hat. Die automatische Erkennung kann sich irren. Die Zeiten beziehen sich auf die Textbearbeitung auf einem Mac.",
  look:"Ein Beispiel prüfen",prev:"Vorheriges Beispiel",next:"Nächstes Beispiel",example:["Eingabe","Referenz","Ausgabe"],review:"Prüfung angefordert",pass:"Ohne Prüfung",must:"Prüfung erforderlich",source:"Systemdetails",
  how:"So werden die Werte berechnet",method:"Alle Systeme erhalten dieselben synthetischen Transkripte. Für jeden Text teilen wir die Editierdistanz in Zeichen zur nächsten zulässigen Referenz durch deren Länge. Die Tabelle zeigt den Mittelwert. Das Intervall unter dem Beispiel vergleicht das System mit der unveränderten Eingabe. Dafür ziehen wir wiederholt Stichproben aus den Szenariofamilien.",
  limit:"Das Kernset enthält brasilianisches Portugiesisch, Englisch und gemischtsprachige Nachrichten. Deutsch wird separat ausgewertet. Einige Regeln wurden nach Sichtung öffentlicher Beispiele entwickelt. Der Test misst die Textbearbeitung. Er belegt weder die Qualität der Spracherkennung noch die Sicherheit oder eine weltweite Platzierung.",
  protocol:"Testverfahren lesen",data:"Ergebnisse herunterladen",delta:"Differenz zur Eingabe · 95%-Intervall",error:"Daten konnten nicht geladen werden. Seite neu laden.",units:"Prozentpunkte",
  models:{identity:"Eingabe kopieren","dizfio-d":"DizFIO D (experimentell, Englisch)","all-edits":"Alle zulässigen Änderungen","all-edits-b":"Änderungen + Prozentregel",native:"Nexos lokal"}
 }
};
const codes=["core","pt-BR","en","mixed","de"];
const query = new URLSearchParams(location.search);
let lang=[query.get("lang"),navigator.language.slice(0,2),"en"].find(x=>Object.hasOwn(locales,x));
let track=codes.includes(query.get("track")) ? query.get("track") : "core";
let items, systems, current=null, position=0, sort=1, ascending=true;
const datasets=new Map();
const dataFile=()=>track==="de"?"de.json":"bench.json";
const tr=()=>locales[lang];
const el=(name,txt)=>{const e=document.createElement(name);if(txt!==undefined)e.textContent=txt;return e};
const title=r=>tr().models[r.id]||r.name;
const fmt=(x,n=1)=>x.toLocaleString(lang,{maximumFractionDigits:n,minimumFractionDigits:n});
const stats=r=>track==="core"? r.overall:r.languages[track];
const values=r=>{const m=stats(r);return [title(r),m.mean,m.exact,m.review,m.silent_alarm,m.median_ms]};
function show(){
 const r=systems.find(s=>s.id===current), {c,i}=items[position];
 const [prediction,check]=r.outputs[i];
 $("system").value=current;
 $("sampleMeta").textContent=[c.language,check?tr().review:tr().pass,c.review_required?tr().must:""].filter(Boolean).join(" · ");
 $("counter").textContent=(position+1)+" / "+items.length;
 $("example").replaceChildren();
 [c.verbatim,c.alternatives.join(" / "),prediction].forEach((s,j)=>{
  const line=el("div");line.append(el("dt",tr().example[j]),el("dd",s));$("example").append(line);
 });
 const pair=stats(r).paired;
 $("compare").textContent=pair?tr().delta+"  "+fmt(pair.delta*100)+" "+tr().units+" ["+fmt(pair.low*100)+", "+fmt(pair.high*100)+"]":"";
 $("source").href=r.source.startsWith("https://")?r.source:"https://github.com/davi-1337/uttermark";
 $("source").textContent=tr().source+" ↗";
}
function table(){
 $("head").replaceChildren(el("th","#"));
 tr().columns.forEach((s,i)=>{
  const th=el("th"),btn=el("button",s+(sort===i?(ascending?" ↑":" ↓"):""));
  if(i===sort)th.setAttribute("aria-sort",ascending?"ascending":"descending");
  btn.onclick=()=>{ascending=sort===i?!ascending:i!==2;sort=i;table()};
  th.append(btn);$("head").append(th);
 });
 const ordered=[...systems].sort((a,b)=>{
  const x=values(a)[sort],y=values(b)[sort];
  if(x==null||y==null)return (x==null)-(y==null);
  return (ascending?1:-1)*(sort===0?x.localeCompare(y):x-y);
 });
 $("scores").replaceChildren();
 const max=Math.max(...systems.map(s=>stats(s).mean),0.01);
 let rank=0;
 ordered.forEach((r,i)=>{
  if(i===0||values(r)[sort]!==values(ordered[i-1])[sort])rank=i+1;
  const m=stats(r),row=el("tr"), td=el("td"), name=el("button",title(r));
  name.onclick=()=>{current=r.id;show();$("examples").scrollIntoView({block:"center"})};
  td.append(name);
  const measure=el("td"), bar=el("div"),meter=el("meter");
  meter.max=max;meter.value=m.mean;meter.setAttribute("aria-hidden","true");
  bar.append(meter,el("span",fmt(m.mean*100,2)+"%"));measure.append(bar);
  row.append(el("td",values(r)[sort]==null?"·":rank),td,measure,el("td",m.exact+"/"+m.n),el("td",m.review),el("td",m.silent_alarm),el("td",m.median_ms==null?"–":fmt(m.median_ms,2)));
  $("scores").append(row);
 });
}
function load(){
 const d=tr();
 document.documentElement.lang=lang==="pt"?"pt-BR":lang;
 document.title="UtterMark · "+d.kicker;
 $("locale").value=lang;
 for(const key of ["kicker","title","lede","ranking","look","how","method","limit","explain","protocol","data"])$(key).textContent=d[key];
 for(const key of ["prev","next"])$(key).setAttribute("aria-label",d[key]);
 $("system").setAttribute("aria-label",d.columns[0]);
 $("tabs").replaceChildren();
 codes.forEach((code,i)=>{const b=el("button",d.tabs[i]);b.setAttribute("aria-pressed",String(code===track));
  b.onclick=()=>{track=code;position=0;current=null;sort=1;ascending=true;load()};$("tabs").append(b)});
 try{history.replaceState(null,"","?lang="+lang+"&track="+track)}catch{}
 const file=dataFile(),info=datasets.get(file);
 $("data").href=file;
 // During a slow track switch no previous row or pager may use the new metrics.
 $("examples").hidden=!info;
 if(!info){
  $("head").replaceChildren();
  $("scores").replaceChildren();
  $("stats").textContent=info===null?d.error:"…";
  return;
 }
 systems=info.systems;
 items=info.examples.map((c,i)=>({c,i})).filter(x=>track==="core"||x.c.language===track);
 $("stats").textContent=[systems.length+" "+d.counts[0],items.length+" "+d.counts[1],info.groups+" "+d.counts[2],d.counts[track==="de"?4:3]].join("  ·  ");
 $("system").replaceChildren();
 systems.forEach(r=>{const opt=el("option",title(r));opt.value=r.id;$("system").append(opt)});
 if(!current){
   current=systems[0].id;
   position=Math.max(0,items.findIndex(({c})=>c.verbatim!==c.alternatives[0]&&/\d/.test(c.verbatim)));
 }
 table();show();
}
$("locale").onchange=e=>{lang=e.target.value;load()};
$("system").onchange=e=>{current=e.target.value;show()};
$("prev").onclick=()=>{position=(position+items.length-1)%items.length;show()};
$("next").onclick=()=>{position=(position+1)%items.length;show()};
const ns="http://www.w3.org/2000/svg", wave=document.createElementNS(ns,"svg");
wave.setAttribute("viewBox","0 0 300 152");
for(let i=0;i<48;i++){
 const r=document.createElementNS(ns,"rect");
 const h=6+Math.abs(Math.sin(i*.37)*Math.cos(i*.074))*110+15*Math.sin(i*.9)**2;
 Object.entries({x:3+i*6.2,y:76-h/2,width:4,height:h,rx:2,fill:i>28?"#77aa37":"#14634c"}).forEach(([a,v])=>r.setAttribute(a,v));wave.append(r);
}
$("art").append(wave);
load();
// Fetch each static track once. A delayed response only updates its own view.
for(const file of ["bench.json","de.json"]){
 fetch(file).then(res=>res.ok?res.json():null).catch(()=>null).then(info=>{
  datasets.set(file,info);
  if(file===dataFile())load();
 });
}
