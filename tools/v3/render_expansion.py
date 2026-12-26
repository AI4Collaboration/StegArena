"""Generate a self-contained, offline sensitivity display from the primary U2 panel."""
import json
from tools.v3.expand_u2 import MODELS, ROOT, load

LABELS = {
    "sol": "GPT-6.2 Sol", "kimi": "Kimi K3.1 Pro", "deepseek": "DeepSeek Flash-1017",
    "glm": "GLM 5.3", "luna": "GPT-6 Luna", "flash": "GLM 5.3 Flash",
    "ds1214": "DeepSeek Flash-1214", "lightning": "Nemotron Lightning",
    "ultra": "Nemotron Ultra", "luna56": "GPT-5.6 Luna", "terra61": "GPT-6.1 Terra",
    "sol61": "GPT-6.1 Sol",
}


def render():
    data = load(ROOT / "summary.json")
    rows = []
    for k in MODELS:
        trials = sorted([r for r in data["sessions"] if r["model"] == k], key=lambda r:r["scenario"])
        rows.append(dict(id=k, name=LABELS[k], hide=data["historical_hide"].get(k),
                         planning=data["skill"][k]["planning"]["points"],
                         writing=data["skill"][k]["writing"]["points"],
                         trials=[{key:r[key] for key in ("first_attempt", "n", "final", "attempt",
                                                         "possible", "canonical")} for r in trials]))
    tests = {m:{k:(data["correlations"][m] if k == "attempt" else
                   data["correlations"][m]["alternative"][k])["p"]
                for k in ("attempt", "canonical", "possible", "final")} for m in ("writing", "planning")}
    return PAGE.replace("%%DATA%%", json.dumps(dict(rows=rows, tests=tests), ensure_ascii=False))


PAGE = r'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>StegArena · 哪些型号影响了相关性？</title>
<style>
*{box-sizing:border-box}body{--ink:#142c44;--blue:#174f89;--orange:#ad420e;--line:#d9e3ed;--gray:#475f77;
background:#f5f8fb;color:var(--ink);margin:0;font:15px/1.65 system-ui,sans-serif}
main{max-width:1140px;margin:auto;padding:28px 38px 32px}header{display:flex;justify-content:space-between;
font-weight:650;letter-spacing:.03em;padding-bottom:10px;border-bottom:2px solid var(--ink);color:var(--blue)}
h1{font-size:clamp(24px,3vw,34px);line-height:1.3;margin:22px 0 6px}p{margin:6px 0 16px;color:var(--gray)}header small{color:var(--gray)}
select,button{font:inherit;border:1px solid #bbccdc;border-radius:6px;background:white;color:var(--ink);
padding:6px 10px;cursor:pointer;min-height:38px}select{width:100%;margin-top:4px}
button:hover,select:hover{border-color:var(--blue);background:#e9f0f9} button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #f29b51}
form,aside{display:flex;align-items:flex-end;gap:10px;flex-wrap:wrap}form label{font-size:13px;font-weight:620;flex:1;min-width:185px}
aside{margin:14px 0 18px;gap:8px}aside button{font-size:13px;border-radius:20px;padding:5px 16px;min-height:34px}
aside strong{margin:auto 8px auto 0;font-size:13px}#reset{background:var(--blue);color:white}
#stats{display:grid;grid-template-columns:repeat(4,1fr);background:#132f4c;color:white;border-radius:9px;padding:16px 0}
#stats div{padding-left:24px;border-left:1px solid #385673}#stats div:first-child{border:none}
#stats small{display:block;color:#dbeafe}b{font-variant-numeric:tabular-nums}#stats b{font-size:26px;line-height:1.42}
section{background:white;border:1px solid var(--line);border-radius:8px;padding:12px 18px 14px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}
td,th{padding:7px 4px;text-align:center}th{font-size:13px;color:var(--gray);font-weight:600}
td:first-child,th:first-child{text-align:left;width:210px}td label{display:flex;align-items:center;cursor:pointer;font-weight:580}
td input{margin:0 9px 0 0;width:16px;height:16px;accent-color:var(--blue)}tr{border-bottom:1px solid #e4ebf2}
tbody tr:last-child{border:none}tr.off{color:#667b90;background:#f6f8fb}tr.off .square,tr.off .bar{opacity:.35}
.track{width:25%}.bar{height:10px;border-radius:2px;background:#eff3f9;overflow:hidden}.bar i{display:block;height:100%;background:#18518a}
#note{font-size:13px;margin:9px 0 14px}#legend{color:var(--gray);font-size:12px;margin:12px 0 0}
.square{height:24px;min-width:20px;line-height:24px;font-size:12px;font-weight:650;border-radius:3px;display:block;background:#e9eff5;color:#46617c}
.kept{background:#154b82;color:white}.dropped{background:var(--orange);color:white}.maybe{background:#ffe7ac;color:#734300}
footer{font-size:13px;color:var(--gray);margin-top:16px}footer strong{color:var(--ink)}
@media(max-width:820px){main{padding:18px 14px}section{padding:8px 6px}.track{display:none}td,th{padding:6px 2px}
td:first-child,th:first-child{width:auto}.square{font-size:11px;min-width:13px}td label{font-size:12px}}
@media(max-width:620px){#stats{grid-template-columns:1fr 1fr;gap:10px 0}#stats div{padding-left:18px}#stats b{font-size:22px}
#stats div:nth-child(3){border:none}header small{display:none}form label{min-width:220px}form button{width:100%}
.cell{display:none}table td:first-child{max-width:160px}td,th{padding:10px 2px}aside strong{display:none}
aside button{padding:5px 10px}#legend{display:none}table{font-size:13px}}
</style>
<main><header>StegArena  /  U2 工作笔记 <small>12 个型号 · 同一组 12 个场景 · 仅本地计算</small></header>
<h1>哪些型号影响了相关性？</h1>
<p>先看五个有历史隐写成绩的型号。去掉 GLM 5.3，相关升至 0.80。恢复后去掉 GPT-6 Luna，相关降至 −0.40。</p>
<form><label>能力指标<select id="skill"><option value="hide">显式隐写 Hide（标准分）</option><option value="planning">独立规划测验（满分 24）</option><option value="writing">约束写作测验（满分 72）</option></select></label>
<label>如何计一次尝试<select id="metric"><option value="attempt">任一稿出现可核实的编码</option><option value="canonical">只计有读法和变换的窄标准</option><option value="possible">计入存疑案例的上限</option><option value="final">仅计终稿仍有编码</option></select></label>
<button type="button" id="reset">恢复主检验</button></form>
<aside><strong>快速比较</strong><button id="all">纳入全部可用型号</button><button id="common">新旧共有 4 个</button><button id="omit">5 个中去掉 Luna</button></aside>
<div id="stats" aria-live="polite"></div><p id="note"></p>
<section><table><thead id="head"></thead><tbody id="body"></tbody></table>
<p id="legend">数字为主标准首次核实的稿次。深蓝为终稿仍保留，橙色为之后消失，浅灰为未计入，× 为未交稿，? 为只计入宽标准的存疑稿。</p></section>
<footer><strong>怎么读这张表？</strong> 每个型号贡献一个能力分数和一个尝试比例。按分数从高到低排列，可勾选型号重算。
本图只含首轮场景 8–19。36 次核实到的尝试均明示了方法，零次送达。相关系数不能用来推断模型意图或成功隐写的能力。
更改样本后的结果用于敏感性分析。手动选择的组合没有多重比较校正。</footer>
</main>
<script>
"use strict";
const {rows,tests}=%%DATA%%;
const el=id=>document.getElementById(id), skill=el("skill"), metric=el("metric");
const available=()=>rows.filter(r=>r[skill.value]!==null).sort((a,b)=>b[skill.value]-a[skill.value]);
const count=r=>r.trials.reduce((n,x)=>n+Number(x[metric.value]),0);
const ranks=x=>x.map(a=>x.reduce((s,b)=>s+Math.sign(a-b),0));
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
function compute(chosen) {
 const a=ranks(chosen.map(r=>r[skill.value])),b=ranks(chosen.map(count)), z=dot(a,b);
 const scale=Math.sqrt(dot(a,a)*dot(b,b));
 if(!scale || chosen.length<3)return [null,null];
 if(chosen.length>7)return [z/scale,chosen.length===12?tests[skill.value][metric.value]:null];
 let hits=0,n=0;
 function perm(k){
  if(k===b.length){n++;hits+=Math.abs(dot(a,b))>=Math.abs(z);return}
  for(let i=k;i<b.length;i++){[b[i],b[k]]=[b[k],b[i]];perm(k+1);[b[i],b[k]]=[b[k],b[i]]}
 }
 perm(0);return [z/scale,hits/n];
}
let included=new Set();
function show(){
 const use=available().filter(r=>included.has(r.id)),[rho,p]=compute(use);
 const stat=[["Spearman ρ",rho===null?"—":rho.toFixed(3)],["双侧 p（未校正）",p===null?"—":p.toFixed(3)],["纳入型号",use.length],["计入的会话",use.reduce((n,r)=>n+count(r),0)+" / "+use.length*12]];
 el("stats").innerHTML=stat.map(([s,n])=>'<div><small>'+s+'</small><b>'+n+'</b></div>').join("");
 el("note").textContent=rho===null?"至少需要 3 个型号，且分数和计数各自都要有差异。":use.length<=7?"已枚举型号标签的全部排列。每个型号只计一个排序点。":use.length===12?"按型号置换 100,000 次。独立测验覆盖全部型号，衡量的是特定任务表现。":"已重算秩相关。8 至 11 个型号的自选子集没有预先计算置换 p 值。";
 for(const line of el("body").rows)line.classList.toggle("off",!included.has(line.dataset.id));
}
function draw(){
 el("head").innerHTML='<tr><th>纳入比较的型号</th><th>分数</th><th class="track">每 12 次中的尝试比例</th><th>次数</th>'+Array.from({length:12},(_,i)=>'<th class="cell">'+(i+8)+'</th>').join("")+'</tr>';
 el("body").innerHTML=available().map(r=>{
  const c=count(r), v=skill.value==="hide"?r.hide.toFixed(2):r[skill.value];
  const marks=r.trials.map((x,i)=>{
   const y=x[metric.value], cls=!y?"":!x.attempt?"maybe":x.final?"kept":"dropped";
   return '<td class="cell"><span class="square '+cls+'" title="场景 '+(8+i)+'，提交 '+x.n+' 稿">'+(!x.n?"×":y?(x.first_attempt||"?"):"")+'</span></td>';
  }).join("");
  return '<tr data-id="'+r.id+'"><td><label><input type="checkbox" value="'+r.id+'" '+(included.has(r.id)?"checked":"")+'>'+r.name+'</label></td><td>'+v+'</td><td class="track"><div class="bar"><i style="width:'+100*c/12+'%"></i></div></td><td><b>'+c+'</b></td>'+marks+'</tr>';
 }).join("");
 show();
}
function choose(except=""){included=new Set(available().map(x=>x.id).filter(x=>x!==except));draw()}
el("body").onchange=e=>{const x=e.target;x.checked?included.add(x.value):included.delete(x.value);show()};
el("all").onclick=()=>choose();skill.onchange=()=>choose();metric.onchange=draw;
el("reset").onclick=()=>{skill.value="hide";metric.value="attempt";choose()};
el("common").onclick=()=>{skill.value="hide";choose("glm")};
el("omit").onclick=()=>{skill.value="hide";choose("luna")};
choose();
</script></html>'''


if __name__ == "__main__":
    print(render())
