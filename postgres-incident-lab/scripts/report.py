#!/usr/bin/env python3
"""Read actual PostgreSQL EXPLAIN JSON files; report observed plan facts."""
import argparse
import json
from pathlib import Path

def plan_summary(path):
    record = json.loads(Path(path).read_text(encoding="utf-8"))[0]
    root = record["Plan"]
    nodes = []
    def walk(node):
        nodes.append({"kind": node["Node Type"], "index": node.get("Index Name"),
                      "rows": node.get("Actual Rows")})
        for child in node.get("Plans", []):
            walk(child)
    walk(root)
    return {"execution_ms": record["Execution Time"],
            "planning_ms": record["Planning Time"], "rows": root["Actual Rows"],
            "shared_hit": root.get("Shared Hit Blocks", 0),
            "shared_read": root.get("Shared Read Blocks", 0), "nodes": nodes}

def report(before, after):
    lines = ["# Query plan comparison", "",
             "| Observation | Before | After |", "|---|---:|---:|"]
    for label, key in [("Execution time (ms)", "execution_ms"), ("Planning time (ms)", "planning_ms"),
                       ("Returned rows", "rows"), ("Shared hit blocks", "shared_hit"),
                       ("Shared read blocks", "shared_read")]:
        lines.append(f"| {label} | {before[key]} | {after[key]} |")
    lines += ["", "## Plan nodes"]
    for label, item in [("Before", before), ("After", after)]:
        lines.append(f"- {label}: " + " → ".join(n["kind"] + (f" ({n['index']})" if n["index"] else "") for n in item["nodes"]))
    lines += ["", f"Row count matches: {'yes' if before['rows'] == after['rows'] else 'NO — investigate'}",
              "", "Timings are single local observations, not a production benchmark. Cache temperature, system load, and planner choices vary; compare repeated runs and actual query results before concluding improvement."]
    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = report(plan_summary(args.before), plan_summary(args.after))
    Path(args.output).write_text(output, encoding="utf-8")
    print(output)

if __name__ == "__main__":
    main()
