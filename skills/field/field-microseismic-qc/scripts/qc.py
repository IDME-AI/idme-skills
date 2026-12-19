"""Local catalog audit. Python 3.10+, standard library only."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from report import render

FIELDS = "event_id time kind review chainage_m x_m y_m z_m stations rms_ms error_m energy_j mw".split()
KEYS = "mode project start end geometry network processing site basis min_stations max_rms_ms max_error_m outages blast_windows".split()
HOUR = timedelta(hours=1)


def timestamp(s):
    if not isinstance(s, str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-](?:0\d|1\d|2[0-3]):[0-5]\d)", s) or s.endswith("-00:00"):
        raise ValueError("时间需含明确时区及秒")
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def number(v):
    # Bound precision for exact decimal summation, reject NaN, Inf and unit suffixes.
    if not isinstance(v, str) or not re.fullmatch(r"[+-]?[0-9]{1,12}(?:\.[0-9]{1,9})?", v):
        return None
    return Decimal(v)


def config(c):
    if not isinstance(c, dict) or set(c) != set(KEYS):
        raise ValueError("配置字段不匹配，请对照 shift.json")
    for k in KEYS[:9]:
        if not isinstance(c[k], str) or not c[k].strip():
            raise ValueError("缺失说明 " + k)
    if c["mode"] not in ("synthetic", "field"):
        raise ValueError("mode 必须是 synthetic 或 field")
    if c["mode"] == "field" and any(
            word in c[key] for key in KEYS[1:9] for word in ("演示约定", "示例山岭", "模拟目录", "合成数据")):
        raise ValueError("现场模式不能沿用示例背景或门槛说明")
    for k in KEYS[9:12]:
        if type(c[k]) not in (int, float) or not number(str(c[k])) or c[k] <= 0:
            raise ValueError("门槛须为正数 " + k)
    if type(c["min_stations"]) is not int:
        raise ValueError("测点数须为正整数")
    start, end = map(timestamp, (c["start"], c["end"]))
    if (start.second or start.microsecond or start.utcoffset() != end.utcoffset() or not HOUR <= end-start <= HOUR*24
            or (end-start) % HOUR):
        raise ValueError("需同一固定时区、1 至 24 个完整小时")
    windows = {}
    for k in KEYS[-2:]:
        pairs = c[k]
        if not isinstance(pairs, list):
            raise ValueError("需核实日志并提供区间列表 " + k)
        spans = []
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("区间格式错误 " + k)
            a, b = map(timestamp, pair)
            if not start <= a < b <= end:
                raise ValueError("请将日志区间裁剪到班次内 " + k)
            spans.append((a, b))
        spans.sort()
        if any(p[1] > q[0] for p, q in zip(spans, spans[1:])):
            raise ValueError("请合并重叠区间 " + k)
        windows[k] = spans
    return start, end, windows


def audit(data, c):
    start, end, windows = config(c)
    table = csv.reader(io.StringIO(data, newline=""), strict=True)
    if next(table, []) != FIELDS:
        raise ValueError("CSV 表头或单位不匹配，请对照 events.csv")
    rows, groups = [], defaultdict(set)
    for line, cells in enumerate(table, 2):
        if len(cells) != len(FIELDS):
            raise ValueError(f"第 {line} 条（含表头）列数错误")
        r = dict(zip(FIELDS, cells))
        rows.append(r)
        groups[r["event_id"]].add(tuple(cells))
    seen = set()
    hours = [{"start": (start+i*HOUR).isoformat(), "events": []} for i in range((end-start)//HOUR)]
    for i, h in enumerate(hours):
        a = start+i*HOUR
        loss = sum((max(timedelta(), min(a+HOUR, y)-max(a, x)) for x,y in windows["outages"]), timedelta())
        h["live_s"] = (HOUR-loss).total_seconds()
    for line, r in enumerate(rows, 2):
        eid = r["event_id"]
        r.update(record=line, status="待核", reason="", local_time=None)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", eid):
            r["reason"] = "编号缺失或格式异常"
            continue
        if len(groups[eid]) > 1:
            r["reason"] = "同编号内容冲突，整组待核"
            continue
        if eid in seen:
            r.update(status="重复", reason="与先前同编号记录完全相同")
            continue
        seen.add(eid)
        try:
            t = timestamp(r["time"]).astimezone(start.tzinfo)
        except (ValueError, OverflowError):
            r["reason"] = "时间或时区无效"
            continue
        r["local_time"] = t.isoformat()
        if not start <= t < end:
            r.update(status="窗外", reason="超出班次范围")
            continue
        if any(a <= t < b for a,b in windows["outages"]):
            r["reason"] = "与停采日志冲突"
            continue
        if r["review"] != "confirmed" or r["kind"] not in ("fracture", "blast", "noise"):
            r["reason"] = "类别或复核状态未确认"
            continue
        if r["kind"] != "fracture":
            r.update(status="排除", reason={"noise":"已确认噪声","blast":"已确认爆破"}[r["kind"]])
            continue
        issues = []
        if any(a <= t < b for a,b in windows["blast_windows"]):
            issues.append("落入爆破核查窗，复查波形和施工日志")
        if any(number(r[k]) is None for k in FIELDS[4:8]):
            issues.append("里程或坐标无效")
        if not re.fullmatch("[0-9]{1,6}", r["stations"]) or int(r["stations"]) < c["min_stations"]:
            issues.append("有效测点不足或无效")
        for k, name in [("rms_ms","走时残差 RMS"),("error_m","定位不确定度")]:
            v = number(r[k])
            if v is None or not 0 <= v <= Decimal(str(c["max_"+k])):
                issues.append(name+"超限或无效")
        if issues:
            r["reason"] = " · ".join(issues)
            continue
        notes = []
        if (number(r["energy_j"]) or 0) <= 0:
            notes.append("能量无效，未计入能量统计")
        if number(r["mw"]) is None:
            notes.append("矩震级缺失或无效")
        r.update(status="纳入", reason=" · ".join(notes) or "通过目录筛查")
        hours[(t-start)//HOUR]["events"].append(eid)
    selected = {r["event_id"]:r for r in rows if r["status"]=="纳入"}
    def energy(ids):
        pairs = [(number(selected[i]["energy_j"]),i) for i in ids]
        valid = [(e,i) for e,i in pairs if e is not None and e>0]
        peak = max((e for e,i in valid), default=None)
        return dict(n_energy=len(valid), sum_j=str(sum(e for e,i in valid)) if valid else None,
                    peak_j=str(peak) if valid else None, peak_ids=[i for e,i in valid if e==peak])
    for h in hours:
        h.update(energy(h["events"]), count=len(h["events"]) if h["live_s"] else None)
    counts = Counter(r["status"] for r in rows)
    if len(selected) != sum(h["count"] or 0 for h in hours) or sum(counts.values()) != len(rows):
        raise ValueError("逐时核算失败")
    return dict(config=c, records=len(rows), counts=dict(counts), live_s=sum(h["live_s"] for h in hours),
                hours=hours, rows=rows, **energy(selected))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("配置含重复键")
    return dict(pairs)


def run(events, shift, out):
    raw, meta = events.read_bytes(), shift.read_bytes()
    result = audit(raw.decode("utf-8-sig"), json.loads(meta.decode("utf-8-sig"), object_pairs_hook=unique))
    if result["config"]["mode"] == "field" and raw.decode("utf-8-sig").splitlines() == (
            Path(__file__).resolve().parents[1]/"assets"/"events.csv").read_text(encoding="utf-8-sig").splitlines():
        raise ValueError("内置示例不能作为现场数据使用")
    result["sha256"] = {k:hashlib.sha256(b).hexdigest() for k,b in [("events",raw),("shift",meta)]}
    page = render(result)
    out.mkdir(parents=True, exist_ok=False)
    (out/"audit.json").write_text(json.dumps(result,ensure_ascii=False,indent=2), encoding="utf-8")
    (out/"report.html").write_text(page, encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("records","counts","live_s","sum_j","peak_ids")},ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--shift", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args.events, args.shift, args.out)
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        parser.exit(2, f"未生成新班报，请检查输入或使用新目录。{exc}\n")
