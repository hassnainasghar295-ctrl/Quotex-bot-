const $ = id => document.getElementById(id);
function demoCandles(){
  let p=1.1000, a=[];
  for(let i=0;i<100;i++){
    const o=p, move=(Math.random()-.48)*.002;
    p=Math.max(.5,p+move);
    const c=p, h=Math.max(o,c)+Math.random()*.0008, l=Math.min(o,c)-Math.random()*.0008;
    a.push({open:+o.toFixed(5),high:+h.toFixed(5),low:+l.toFixed(5),close:+c.toFixed(5)});
  }
  return a;
}
$("demo").onclick=()=>{$("data").value=JSON.stringify(demoCandles(),null,2);$("error").textContent="Demo sample loaded. Replace it with real candle data for meaningful analysis.";};
$("analyze").onclick=async()=>{
  $("error").textContent="";
  try{
    const candles=JSON.parse($("data").value);
    const res=await fetch("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({candles})});
    const d=await res.json(); if(!res.ok) throw new Error(d.error||"Analysis failed");
    $("signal").textContent=d.signal; $("confidence").textContent=d.confidence+"%"; $("note").textContent=d.note;
    $("votes").innerHTML=Object.entries(d.strategies).map(([k,v])=>`<div class="rowline"><span>${k.replace("_"," ")}</span><span>${v===1?"Bullish":v===-1?"Bearish":"Neutral"}</span></div>`).join("");
    $("indicators").innerHTML=Object.entries(d.indicators).map(([k,v])=>`<div class="rowline"><span>${k.replaceAll("_"," ")}</span><span>${v??"—"}</span></div>`).join("");
  }catch(e){$("error").textContent=e.message;}
};
$("demo").click();
