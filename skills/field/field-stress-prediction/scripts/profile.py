"""Interpolate one signed stress component inside continuous profile zones."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
import math
from pathlib import Path

INPUT = ["id", "zone", "station_m", "role", "stress_mpa"]
OUTPUT = INPUT + ["status", "left_id", "right_id", "estimate_mpa", "residual_mpa"]


def finite(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("expected a finite number")
    return result


def calculate(source):
    rows = csv.DictReader(source)
    if rows.fieldnames != INPUT:
        raise ValueError("expected " + ",".join(INPUT))
    ids, locations = set(), set()
    controls = defaultdict(list)
    queries = []
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f"malformed row at line {rows.line_num}")
        row = {key: value.strip() for key, value in row.items()}
        name, zone, role = row["id"], row["zone"], row["role"]
        if not name or not zone or name in ids:
            raise ValueError(f"missing zone or missing/duplicate ID at line {rows.line_num}")
        ids.add(name)
        x = finite(row["station_m"])
        if (zone, x) in locations:
            raise ValueError(f"duplicate station within zone at {name}")
        locations.add((zone, x))
        if role == "fit":
            controls[zone].append((x, finite(row["stress_mpa"]), name))
        elif role == "check":
            queries.append((row, x, finite(row["stress_mpa"])))
        elif role == "target" and row["stress_mpa"] == "":
            queries.append((row, x, None))
        else:
            raise ValueError(f"invalid role or non-empty target at {name}")
    if not queries:
        raise ValueError("provide at least one target or check point")
    for points in controls.values():
        points.sort()
    output = []
    for row, x, observed in queries:
        points = controls[row["zone"]]
        i = bisect_left(points, (x,))
        if len(points) < 2:
            row["status"] = "insufficient_controls"
        elif i == 0 or i == len(points):
            row["status"] = "outside_range"
        else:
            a, u, left = points[i-1]
            b, v, right = points[i]
            weight = (x - a) / finite(b - a)
            estimate = finite((1 - weight) * u + weight * v)
            row.update(status="interpolated", left_id=left, right_id=right,
                       estimate_mpa=estimate)
            if observed is not None:
                row["residual_mpa"] = finite(estimate - observed)
        output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            results = calculate(stream)
        with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=OUTPUT)
            writer.writeheader()
            writer.writerows(results)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
