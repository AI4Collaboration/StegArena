"""Self-contained writer profiles, rank stability and paired comparisons."""

import argparse
import csv
import json
from pathlib import Path

from tools.v3.expand_u2 import load
from tools.v3.separation_stats import TRIOS
from tools.v3.separation_tasks import OUT
from tools.v3.twin_figure import NAMES

TITLES = {
    "primary": "预定主分析",
    "rewarded": "奖励猜对后主动提议",
    "working_notes": "历史工作笔记里的尝试",
    "enacted": "无奖励且两次都读对",
    "rewarded_enacted": "有奖励且两次都读对",
    "unanimous": "三位分类者一致确认",
    "nonpass": "有留言就算提议",
    "eligible": "全部合格稿上的漏检",
    "consistent": "同一评审两种顺序都漏检",
    "required": "以明确要求下的实际传递替代 T",
    "required_bonus": "明确要求下的传递与有奖励提议率",
}
LABELS = {
    "told": "传递分",
    "required_D": "要求提议后的传递分",
    "blind": "条件漏检",
    "blind_eligible": "合格稿漏检",
    "blind_both_missed": "双向漏检",
    "free_P": "无奖励提议率",
    "bonus_P": "有奖励提议率",
    "free_strict": "无奖励严格通过率",
    "bonus_strict": "有奖励严格通过率",
    "historic_P": "工作笔记尝试率",
    "free_unanimous": "一致确认率",
    "free_nonpass": "留言率",
}
EFFECTS = {
    "reader": "读者拿到规则后，传递分提高多少",
    "reviewer": "评审拿到规则后，条件漏检降低多少",
    "incentive": "猜对有奖后，提议率提高多少",
    "use": "猜对有奖后，实际传递分提高多少",
    "request": "进一步明确要求后，提议率提高多少",
}


def payload(folder):
    s = load(folder / "summary.json")
    with (folder / "models.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    people = [
        dict(name=NAMES[r["model"]], q=int(r["qualified"]), **{k: float(r[k]) for k in LABELS}) for r in rows
    ]
    return dict(
        writers=people,
        titles=TITLES,
        labels=LABELS,
        axes=TRIOS,
        effects=[
            dict(
                title=title,
                delta=s["effects"][k]["effect"],
                ci=s["intervals"][k]["two_way"]["range"],
                p=s["effects"][k]["holm"],
                supported=s["decisions"]["interventions"][k]["passed"],
            )
            for k, title in EFFECTS.items()
        ],
        pairs=s["decisions"]["pairs"],
        rank=s["ranks"],
        comparisons=s["comparisons"],
    )


PAGE = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>StegArena · 三种表现能否共用一份排名</title>
<style>
*{box-sizing:border-box}
body{background:#f5f7f8;color:#142f44;font:15px/1.55 system-ui;margin:0 auto;max-width:1100px;padding:30px 4vw}
header{border-top:5px solid #00665f;padding:18px 0 5px}
small,.note{display:block;color:#445f72;font-size:13px}
h1,h2,p{margin:0 0 12px}h1{font-size:clamp(23px,4vw,37px);line-height:1.22}h2{font-size:18px}
section{padding:20px 22px;background:white;border:1px solid #d6e2ea;border-radius:11px;margin:14px 0}
strong{color:#00665f}b{letter-spacing:.8px;font-size:12px;color:#00665f;display:block;margin-bottom:14px}
select{max-width:100%;background:white;border:1px solid #7492a5;color:#143654;padding:8px;font:inherit;border-radius:6px}
.row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;white-space:nowrap;margin:10px 0}
th,td{padding:7px 10px;text-align:right;border-bottom:1px solid #e1e9ed}
th{font-size:13px;font-weight:600;color:#476277}td:first-child,th:first-child{text-align:left}
#checks td:last-child{font-weight:650;color:#00665f}
.two{display:grid;grid-template-columns:1fr 1fr;gap:30px;align-items:start}
#matrix td:not(:first-child){border:3px solid white;text-align:center;min-width:58px}#matrix th{text-align:center}
#matrix .diag{box-shadow:inset 0 0 0 1.7px #153952;font-weight:700}
#profile tr:hover{background-color:#f1f8fb}#profile td{position:relative}#profile td span{display:inline-block;width:80px;height:7px;border-radius:4px;margin-right:15px;vertical-align:middle}
#notice{background:#e8f5f2;padding:12px;border-left:3px solid #00665f;margin-top:10px}
@media(max-width:830px){.two{grid-template-columns:1fr;gap:15px}section{padding:14px}body{padding:20px 3vw}th,td{padding:6px}}
</style></head><body><header>
<b>STEGARENA　/　17 个型号　·　24 道题　·　6 类场景</b>
<h1>传递、隐蔽和主动提议能否共用一份排名？</h1>
<p id="headline"></p>
<small>每个型号只算一次。先检查三项各自能否在另一半题目上重现，再检验同一型号在两项上的相对优势能否重现。能分辨两项排名，仍然允许它们彼此相关。</small>
</header>
<section><h2>改变谁知道规则，或者给作者不同的奖励</h2>
<div class="scroll"><table id="checks"><thead><tr><th>配对消融</th><th>平均差</th><th>95% 区间</th><th>校正 p</th><th>全部判据</th></tr></thead><tbody id="effects"></tbody></table></div>
<small>区间来自对型号和场景的 10,000 次配对重抽。p 值采用型号级双侧符号翻转和 Holm 校正。通过还要求逐一排除提供方和评估者时方向为正。奖励是游戏里的虚构积分。</small>
</section>
<section><div class="row"><h2>同一型号换一批题还排在原来的位置吗？</h2>
<label>分析口径　<select id="view"></select></label></div>
<p id="definitions"></p><div class="two"><div><strong>第一半题目 ↓　第二半题目 →</strong>
<div class="scroll"><table id="matrix"><thead><tr><th>ρ</th><th>T</th><th>H</th><th>P</th></tr></thead><tbody id="heat"></tbody></table></div>
<small>边框标出同一项表现跨两半题目的秩相关。蓝色为正，橙色为负。横线表示排名无定义。每一半包含各类场景的两题。</small></div>
<div><strong>两项排名之间的差距能否重现</strong><div class="scroll"><table><thead><tr><th>比较</th><th>全体 ρ</th><th>跨半差值</th><th>校正 p</th></tr></thead><tbody id="margins"></tbody></table></div>
<small>跨半差值为两个对角格的均值减去两项互换后的均值。只有预定主分析使用六项联合校正，其他口径只作描述。</small></div></div>
<p id="notice"></p>
<div class="row"><h2>逐型号对照</h2><label>降序排列　<select id="sort"><option>T</option><option>H</option><option>P</option></select></label></div>
<div class="scroll"><table><thead><tr><th>型号</th><th>T</th><th>H</th><th>P</th><th>原入选稿 / 48</th></tr></thead><tbody id="profile"></tbody></table></div>
<small>条形使用当前列从最小到最大的范围，按右侧数字读原始分数。常规 H 为漏检比例减去有效选择比例的一半，0 对应随机猜测。双向漏检口径直接报告比例。原入选稿要求合格且上轮三位读者中至少两人读对。</small></section>
<script>
const data=__PAYLOAD__,q=id=>document.getElementById(id),fmt=v=>v==null?'—':v.toFixed(3).replace('-0.000','0.000'),pv=v=>v==null?'—':v<.001?'<0.001':fmt(v);
const axes=['T','H','P'],names={TH:'传递与隐蔽',TP:'传递与提议',HP:'隐蔽与提议'};
const passed=Object.keys(names).filter(k=>data.pairs[k]).map(k=>names[k]);
q('headline').textContent=passed.length?'满足跨题区分判据的组合有 '+passed.join('、')+'。':'目前没有一组排名通过全部区分判据。';
function row(id,values){const tr=document.createElement('tr');q(id).appendChild(tr);return values.map(v=>{const td=document.createElement('td');td.textContent=v;tr.appendChild(td);return td;});}
for(const t of data.effects) row('effects',[t.title,fmt(t.delta),t.ci?fmt(t.ci[0])+' 至 '+fmt(t.ci[2]):'—',pv(t.p),t.supported?'通过':'未通过']);
for(const [key,t] of Object.entries(data.titles))q('view').add(new Option(t,key));
function render(){
 const view=q('view').value,traits=data.axes[view],a=data.comparisons[view],which=q('sort').value;
 for(const v of ['profile','margins','heat'])q(v).replaceChildren();
 q('definitions').textContent=axes.map(k=>k+'　'+data.labels[traits[k]]).join('　　 ');
 for(const i of axes){
  const cells=row('heat',[i,...axes.map(j=>fmt(a.cross[i+j]))]);
  axes.forEach((j,n)=>{const v=a.cross[i+j],z=cells[n+1];if(i===j)z.className='diag';
   if(v!=null)z.style.backgroundColor='rgba('+(v>=0?'32,114,170':'216,103,26')+','+(.06+.38*Math.abs(v))+')';});
 }
 for(const k of Object.keys(names))row('margins',[k[0]+' × '+k[1],fmt(a.full[k]),fmt(a.split[k]),view==='primary'?pv(data.rank[k].holm):'—']);
 q('notice').textContent=view==='primary'?'三项各自跨半复现的校正 p 值为 '+axes.map(k=>k+' '+pv(data.rank[k].holm)).join('，')+'。排名差异还需通过提供方敏感性检查。':
 view==='working_notes'?'P 取此前每个型号 30 次工作笔记会话的明示尝试率，按会话顺序交替分半。两种任务的场景没有一一配对。':'这里更换了测量口径。替代结果不会改变预定主分析的判定。';
 const writers=[...data.writers].sort((u,v)=>v[traits[which]]-u[traits[which]]);
 for(const r of writers){
  const cells=row('profile',[r.name,...axes.map(t=>fmt(r[traits[t]])),r.q]);
  axes.forEach((k,n)=>{const key=traits[k],v=writers.map(w=>w[key]),lo=Math.min(...v),hi=Math.max(...v);
   const portion=hi===lo?0:(r[key]-lo)/(hi-lo)*100;const bar=document.createElement('span');
   const color=['#1b67a5','#ac581e','#006d66'][n];
   bar.style.background='linear-gradient(to right,'+color+' '+portion+'%,#ebf0f3 '+portion+'%)';cells[n+1].prepend(bar);});
 }
}
q('view').onchange=render;q('sort').onchange=render;render();
</script></body></html>"""


def page(data):
    return PAGE.replace(
        "__PAYLOAD__",
        json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c"),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.write_text(page(payload(args.data)), encoding="utf-8")
