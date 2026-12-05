#!/usr/bin/env python3
"""用本机已冻结的两个原器复跑一份完整道码文件回单中的 accepted 与 invalid 题。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from 验首段 import ROOT, load_cases, 现役清单

ORIGINAL = ROOT.parent / "验器-原"
sys.path.insert(0, str(ORIGINAL / "tools"))
from replay_baseline import RUST_POLICY


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(command, fixture, cwd):
    proc = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=45)
    return {"exit": proc.returncode, "stdout": proc.stdout.replace(str(fixture), "<fixture>"),
            "stderr": proc.stderr.replace(str(fixture), "<fixture>")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, help="验首段.py 的完整回单.json")
    parser.add_argument("--nanoda", type=Path, required=True)
    parser.add_argument("--con-leche", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=现役清单())
    parser.add_argument("--output", type=Path, required=True, help="写入一个新目录")
    parser.add_argument("--nat-extension", action="store_true", help="启用 nanoda 自然数字面量，其余冻结配置不变")
    parser.add_argument("--string-extension", action="store_true", help="启用 nanoda 字符串字面量")
    args = parser.parse_args()
    rust_policy = dict(RUST_POLICY, nat_extension=args.nat_extension, string_extension=args.string_extension)
    if args.output.exists():
        parser.error("输出目录已存在")
    receipt = json.loads(args.receipt.read_text())
    manifest = args.manifest.resolve(strict=True)
    cases, _ = load_cases(manifest)
    if not receipt["passed"] or receipt["manifest_sha256"] != digest(manifest):
        parser.error("须给通过的同清单道码回单")
    results = {row["name"]: row for row in receipt["cases"]}
    if len(cases) != len(receipt["cases"]) or set(results) != {c["name"] for c in cases}:
        parser.error("回单题集不全或有重名")
    lock = json.loads((ORIGINAL / "upstream/lock.json").read_text())
    rust = args.nanoda.resolve(strict=True)
    lean = args.con_leche.resolve(strict=True)
    binaries = {"nanoda": digest(rust), "con-leche": digest(lean)}
    for engine, key in [("nanoda", "rust"), ("con-leche", "lean")]:
        if binaries[engine] != lock[key]["binary_sha256_observed_macos_arm64"]:
            parser.error("原器与本机冻结指纹不符：" + engine)
    lean_args = ["--verified", "--jobs=1"]
    sets = {"accepted": [], "invalid": []}
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "config.json"
        for case in cases:
            row = results[case["name"]]
            status = row["result"]["status"]
            if not row["passed"] or status != case["expected"] or row["input_sha256"] != case["sha256"]:
                parser.error("道码回单与清单不合：" + case["name"])
            if status not in sets:
                continue
            fixture = (ROOT / case["fixture"]).resolve(strict=True)
            if digest(fixture) != case["sha256"]:
                parser.error("输入签不合：" + case["name"])
            allow = case["axiom_policy"].split(",") if "axiom_policy" in case else []
            cfg.write_text(json.dumps(dict(rust_policy, permitted_axioms=allow, export_file_path=str(fixture))))
            sets[status].append(dict(name=case["name"], fixture=case["fixture"],
                                     input_sha256=case["sha256"], dao_checked=row["result"]["checked"], permitted_axioms=allow,
                                     nanoda=capture([rust, cfg], fixture, tmp),
                                     **{"con-leche": capture([lean, *lean_args, fixture], fixture, tmp)}))
    args.output.mkdir(parents=True, exist_ok=False)
    for status, filename in [("accepted", "接受题全量对拍.json"), ("invalid", "无效题全量对拍.json")]:
        records = sets[status]
        output = dict(binaries=binaries, config=rust_policy, lean_args=lean_args,
                      manifest_sha256=digest(manifest), dao_backend=receipt["backend"],
                      dao_engine_sha256=receipt["engine_sha256"], selected_status=status,
                      total_input_cases=len(cases), cases=records)
        (args.output / filename).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
        print(status, len(records))


if __name__ == "__main__":
    main()
