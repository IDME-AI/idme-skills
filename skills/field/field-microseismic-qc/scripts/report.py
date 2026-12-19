"""Self-contained Chinese shift report, no network resources."""
from datetime import datetime
from html import escape as esc
from math import sqrt

CSS = """
*{box-sizing:border-box}body{margin:0;background:#edf2f3;color:#132f40;font:15px/1.65 'Segoe UI','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1170px;margin:30px auto;padding:0 20px}
header{background:#102f41;color:white;padding:28px 34px;border-radius:18px 18px 0 0}
header div,.row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header div{color:#8cdbcb;letter-spacing:2px;font-size:13px}
h1{font-size:30px;margin:14px 0 4px}header span{color:#d1e1e8}strong{font-size:13px;letter-spacing:1px;background:#fce4b7;color:#603906;border-radius:4px;padding:3px 10px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);background:white;padding:20px 10px;border-radius:0 0 18px 18px}
.stats div{padding:0 24px;border-right:1px solid #e4edee}.stats div:last-child{border:0}
b{font:600 32px/1.5 'Segoe UI',sans-serif;color:#006f68}small{display:block;color:#536d7c;font-size:13px}
section,details{background:white;border-radius:16px;padding:22px 30px;margin:16px 0}
h2,summary{margin:0;font-size:19px;font-weight:650}summary{cursor:pointer}p{margin:8px 0}
.scroll{overflow:auto}svg{display:block;width:100%;min-width:780px}
.note{background:#fff5df;border-left:4px solid #cc831a;padding:10px 16px;margin:6px 0;color:#6e4817}
table{width:100%;border-collapse:collapse;text-align:left;font-size:14px;margin:12px 0;white-space:nowrap}
td,th{padding:8px;border-bottom:1px solid #e1e8ea}th{color:#496675;background:#f1f6f7}
td:last-child{min-width:175px;white-space:normal}tr:hover{background:#f8fbfb}
select{border:1px solid #bed1d6;background:white;border-radius:5px;padding:6px;color:inherit}
em{font-style:normal;color:#996016}footer{font-size:13px;color:#47616e;margin:16px 6px}
details,footer,.stats,td{overflow-wrap:anywhere}
@media(max-width:760px){main{padding:0 8px;margin:8px auto}.stats{grid-template-columns:repeat(2,1fr);gap:16px}.stats div,header,section,details{padding:14px}h1{font-size:22px}b{font-size:25px}}
@media print{body{background:white}main{margin:0;padding:0}*{print-color-adjust:exact}section,.stats,header{break-inside:avoid}svg{min-width:0}table{font-size:10px;white-space:normal}td,th{padding:3px}td:last-child{min-width:80px}select{display:none}tr[hidden]{display:table-row}}
"""


def chart(d, keep):
    c = d["config"]
    start = datetime.fromisoformat(d["hours"][0]["start"])
    n = len(d["hours"])
    step = 924/n
    def pos(t):
        return 92+(datetime.fromisoformat(t.replace("Z","+00:00"))-start).total_seconds()/3600*step
    svg = ['<svg viewBox="0 0 1060 358" role="img" aria-label="事件发生时间与桩号，逐时辐射能" fill="#486675" font-size="12"><defs><pattern id="gap" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7L7 0" stroke="#b0c0c8"/></pattern></defs>']
    def label(x,y,msg,anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}">{esc(str(msg))}</text>')
    for key, color in [("outages","url(#gap)"),("blast_windows","#ffdaa0")]:
        for a,b in c[key]:
            svg.append(f'<rect x="{pos(a)}" y="30" width="{max(.7,pos(b)-pos(a))}" height="265" fill="{color}"/>')
    ys = [float(r["chainage_m"]) for r in keep]
    label(6,20,"桩号 / m","start")
    label(6,223,"能量 / J","start")
    if ys:
        low, high = min(ys),max(ys)
        if high == low:
            low,high = low-1,high+1
        for j in range(5):
            y = 178-32*j
            svg.append(f'<path d="M92 {y}h924" stroke="#dde7e8"/>')
            label(78,y+5,f"{low+j*(high-low)/4:.2f}","end")
    else:
        label(554,111,"无纳入记录")
    top = max([float(h["sum_j"] or 0) for h in d["hours"]])
    for i,h in enumerate(d["hours"]):
        x = 92+i*step
        label(x,318,h["start"][11:16])
        label(x+step/2,343, "缺测" if h["count"] is None else str(h["count"])+" 次")
        svg.append(f'<path d="M{x} 30v265" stroke="#d9e6e8" stroke-dasharray="3 5"/>')
        bar = float(h["sum_j"] or 0)/top*57 if top else 0
        if bar:
            svg.append(f'<rect x="{x+step*0.22}" y="{295-bar}" width="{step*.56}" height="{bar}" rx="3" fill="#247883"/>')
        if h["live_s"]:
            label(x+step/2,288-bar,h["sum_j"] or "—")
    label(1016,318,c["end"][11:16])
    label(78,343,"纳入","end")
    for r in keep:
        x = pos(r["local_time"])
        y = 178-128*(float(r["chainage_m"])-low)/(high-low)
        peak = r["event_id"] in d["peak_ids"]
        color = "#c16a17" if peak else "#00887d"
        e = safe_energy(r)
        radius = 5+6*sqrt(float(e)/float(d["peak_j"])) if e else 5
        tip = f'{r["event_id"]} · {r["local_time"]} · {r["chainage_m"]} m · {e or "—"} J'
        svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" stroke="white" stroke-width="1.5"><title>{esc(tip)}</title></circle>')
        if len(keep)<=15:
            label(x,y-15,r["event_id"][:10])
    return "".join(svg)+"</svg>"


def safe_energy(r):
    return None if "能量无效" in r["reason"] else r["energy_j"]


def render(d):
    c, counts = d["config"],d["counts"]
    keep = [r for r in d["rows"] if r["status"]=="纳入"]
    badge = "合成数据 · 教学演示" if c["mode"]=="synthetic" else "现场目录 · 待专业复核"
    order = ["纳入","待核","排除","重复","窗外"]
    balance = "　·　".join(f"{k} {counts.get(k,0)}" for k in order)
    stats = [
        ("纳入破裂事件",len(keep),"次",f'原始 {d["records"]} 条，待核 {counts.get("待核",0)} 条'),
        ("有效辐射能小计",d["sum_j"] or "—","J",f'能量有效 {d["n_energy"]} / {len(keep)} 次'),
        ("最大有效单次能量",d["peak_j"] or "—","J","、".join(d["peak_ids"]) or "未提供有效能量"),
        ("日志可用时长",f'{d["live_s"]/3600:.4g}',"h",f'班次共 {len(d["hours"])} h')]
    metrics = "".join(f'<div>{a}<br><b>{v}</b> {u}<small>{s}</small></div>' for a,v,u,s in stats)
    note = []
    for h in d["hours"]:
        if h["live_s"]<3600:
            note.append(f'{h["start"][:16].replace("T"," ")} 起一小时可用 {h["live_s"]/60:.4g} 分钟')
    if note:
        note = ["，".join(note)+"。缺测期间活动未知，部分覆盖时段仅列观测值。"]
    if len(keep)!=d["n_energy"]:
        note.append("有纳入事件缺少有效能量，小计和最大值仅覆盖有效子集。")
    warning = '<div class="note">'+" ".join(note)+'</div>' if note else ""
    opts = "".join(f'<option>{k}</option>' for k in order)
    rows = []
    for r in d["rows"]:
        status = r["status"]
        values = [r["record"],r["event_id"],(r["local_time"] or r["time"]).replace("T"," "),r["chainage_m"],
                  r["energy_j"],r["mw"],r["stations"],r["rms_ms"],r["error_m"],r["reason"]]
        cells = "".join(f'<td>{esc(str(v)) if v!="" else "—"}</td>' for v in values)
        tag = "<em>待核</em>" if status=="待核" else status
        rows.append(f'<tr data-status="{status}"><td>{tag}</td>{cells}</tr>')
    meta = "".join(f"<p>{name}　{esc(c[k])}</p>" for k,name in [
        ("network","阵列"),("site","施工与地质"),("geometry","坐标"),("processing","处理"),("basis","依据")])
    for k,name in [("outages","停采"),("blast_windows","爆破核查窗")]:
        meta += f'<p>{name}　'+("、".join(esc(a+" 至 "+b) for a,b in c[k]) or "无")+"</p>"
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>深地微震 | {esc(c['project'])} · {badge}</title><style>{CSS}</style>
<main><header><div>DEEP / 微震监测　　01　班次复核<strong>{badge}</strong></div>
<h1>{esc(c['project'])}　微震事件班报</h1><span>{c['start'].replace('T',' ')}　至　{c['end'].replace('T',' ')}　·　含起点，不含终点</span></header>
<div class="stats">{metrics}</div>
<section><div class="row"><h2>事件沿洞轴的分布</h2><small>● 纳入事件　<em>● 能量最大　▏爆破核查窗</em>　▧ 停采</small></div>
<small>横轴为班次时间，纵轴为沿线里程。下图柱高为每小时有效辐射能小计，悬停圆点可看详情。</small>
<div class="scroll">{chart(d,keep)}</div>{warning}
<small>— 表示没有可加总的有效能量。桩号为目录估计值，未绘定位误差范围。仅凭本班目录无法判定裂隙迁移或岩爆等级。</small></section>
<section><div class="row"><h2>逐条复核</h2><select aria-label="筛选处置状态" onchange="document.querySelectorAll('tbody tr').forEach(r=>r.hidden=this.value!='全部记录'&&r.dataset.status!=this.value)"><option>全部记录</option>{opts}</select></div>
<p>{balance}</p><small>表中保留原始数值。只统计纳入行，复核时请结合波形、施工与授时日志，核查定位结果。</small>
<div class="scroll"><table><thead><tr>{''.join('<th>'+f+'</th>' for f in ['状态','序号','编号','时间 / 含时区','桩号 m','能量 J','Mw','测点','RMS ms','误差 m','依据或复核项'])}</tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
<details><summary>展开查看监测背景、筛查条件与文件指纹</summary>{meta}
<p>有效测点 ≥ {c['min_stations']}，走时残差 RMS ≤ {c['max_rms_ms']} ms，定位不确定度 ≤ {c['max_error_m']} m。条件仅适用于本配置。</p>
<small>SHA-256 / CSV　{d['sha256']['events']}<br>SHA-256 / JSON　{d['sha256']['shift']}</small></details>
<footer>目录级辅助统计　/　参考 DB51/T 3231—2024 附录 B、C 的记录与报告要素。未独立验证波形、监测完整性或定位精度。不得据此签发预警或作出施工安全决策。</footer></main></html>"""
