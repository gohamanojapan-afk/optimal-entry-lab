"use strict";
function parseCSV(text){
 const lines=text.replace(/^\uFEFF/,"").trim().split(/\r?\n/);
 const keys=lines.shift().split(",").map(s=>s.trim().toLowerCase());
 const required=["date","open","high","low","close","volume"];
 if(required.some(k=>!keys.includes(k))) throw Error("CSV列が不足しています");
 let prev="";
 return lines.map(line=>{
  const fields=line.split(",");
  if(fields.length!==keys.length) throw Error("CSV列数が不正です");
  const get=k=>fields[keys.indexOf(k)].trim();
  const date=get("date"), [open,high,low,close,volume]=required.slice(1).map(k=>get(k)===""?NaN:Number(get(k)));
  if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(Date.parse(date))||new Date(date).toISOString().slice(0,10)!==date||date<=prev||![open,high,low,close].every(v=>Number.isFinite(v)&&v>0)||!Number.isFinite(volume)||volume<0||low>Math.min(open,close)||high<Math.max(open,close)) throw Error("日付または四本値が不正です: "+date);
  prev=date;return {date,open,high,low,close,volume};
 });
}
function localCompare(bars,start,end){
 const h=bars.filter(b=>b.date<start).slice(-20), w=bars.filter(b=>b.date>=start&&b.date<=end);
 if(h.length<20||!w.length||w[0].date!==start||w.at(-1).date!==end)throw Error("参照20営業日と開始・終了日のデータが必要です");
 const c=h.map(b=>b.close).sort((a,b)=>a-b);
 const limits=[null,Math.min(...h.map(b=>b.low)),c.reduce((a,b)=>a+b,0)/c.length,(c[9]+c[10])/2,h.at(-1).close*.97];
 const results=limits.map((limit,i)=>{
  const b=w.find(b=>limit===null||b.low<=limit);
  return {name:["即時購入","過去最安値","過去平均","過去中央値","3%下落待機"][i],date:(b||w.at(-1)).date,cost:b?(limit===null?b.open:Math.min(b.open,limit)):w.at(-1).close};
 });
 let states=new Map([[0,0]]);
 w.forEach((b,i)=>{
  const next=new Map(),last=i===w.length-1;
  for(const [q,cost] of states){
   for(let n=0;n<=5;n++){
    if(last?n!==1:(q===0?n>1:n===0||Math.abs(n-q)>1))continue;
    const d=n-q, v=cost+d*(d>0?b.low:last?b.close:b.high);
    if(v<(next.get(n)??Infinity))next.set(n,v);
   }
  }
  states=next;
 });
 return {results,oracle:states.get(1),sessions:w.length};
}
if(typeof module!=="undefined")module.exports={parseCSV,localCompare};
if(typeof document!=="undefined"&&document.getElementById("localrun"))document.getElementById("localrun").onclick=async()=>{
 const out=document.getElementById("localout");out.textContent="";
 try{
  const f=document.getElementById("csv").files[0];if(!f)throw Error("CSVを選択してください");
  const r=localCompare(parseCSV(await f.text()),document.getElementById("start").value,document.getElementById("end").value);
  const p=document.createElement("p");p.textContent="事後最適解: "+r.oracle.toFixed(2)+" 円 / "+r.sessions+"営業日（費用なし、欠損営業日・分割未検証）";out.append(p);
  const table=document.createElement("table");
  for(const row of [["手法","購入日","取得単価"],...r.results.map(x=>[x.name,x.date,x.cost.toFixed(2)])]){
   const tr=table.insertRow();for(const v of row)tr.insertCell().textContent=v;
  }out.append(table);
 }catch(e){out.textContent=e.message;}
};
