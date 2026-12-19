"""Generate a planning table for the common compression path. Python 3.9+."""
import argparse
import csv
import math
import random

def main():
    p = argparse.ArgumentParser(description="固定 σ3 的岩石压缩试验设计，输出名义值，暂不可上机")
    p.add_argument("--s3", type=float, required=True, help="MPa")
    p.add_argument("--s2", nargs="+", type=float, required=True, help="各组 MPa")
    p.add_argument("--lengths", nargs=3, type=float, required=True, help="沿 1 2 3 方向的长度 mm")
    p.add_argument("--blocks", type=int, required=True, help="完整区组数，每组每区组一件")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--f2-limit", type=float, help="第二轴已换算的单面可用名义力上限 kN")
    p.add_argument("--out", required=True, help="新 CSV 文件路径")
    a = p.parse_args()
    if a.blocks < 1 or any(not math.isfinite(t) or t <= 0 for t in [a.s3,*a.s2,*a.lengths]):
        p.error("应力、尺寸与区组数必须为有限正值")
    x,y,z = a.lengths
    area = [y*z,x*z,x*y]
    cap = a.f2_limit
    if cap is not None and (not math.isfinite(cap) or cap <= 0):
        p.error("第二轴上限应为有限正值")
    def check(s):
        force = s*area[1]/1000
        if cap is None:
            return "未核"
        if force > cap:
            return f"超限 {force-cap:.8g} kN"
        return "达到上限" if force == cap else "低于上限"
    if min(a.s2) < a.s3 or len(set(a.s2)) != len(a.s2):
        for s in a.s2:
            print(s, "σ2小于σ3" if s < a.s3 else "应力序满足", check(s), flush=True)
        p.error("各 σ2 必须互异且 ≥ σ3，请核对物理轴")
    rng = random.Random(a.seed)
    rows = []
    for block in range(1,a.blocks+1):
        levels = list(enumerate(a.s2,1))
        rng.shuffle(levels)
        for group,s in levels:
            forces = [s*area[0]/1000,s*area[1]/1000,a.s3*area[2]/1000]
            if any(not math.isfinite(t) or t <= 0 for t in area+forces):
                p.error("数值范围异常，请核对单位")
            rows.append([len(rows)+1,f"B{block:02}-G{group:02}",
                         "等侧压对照" if s==a.s3 else "差异侧压",
                         s,a.s3,*area,*forces,cap,check(s),"待测","仅设计"])
    with open(a.out,"x",encoding="utf-8-sig",newline="") as f:
        w = csv.writer(f)
        w.writerow(["计划顺序","分配位","末段条件","σ2_MPa","σ3_MPa",
                    "A1_mm2","A2_mm2","A3_mm2","轴向段起点F1_kN",
                    "F2_kN","F3_kN","F2上限_kN","F2初筛","峰值σ1_MPa","状态"])
        w.writerows(rows)
    print(len(rows),"件，未含预试和备用。未核组合工况。")
    for s in a.s2:
        print(s, "MPa", check(s))

if __name__ == "__main__":
    main()
