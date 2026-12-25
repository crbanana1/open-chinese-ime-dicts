#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #08: China Administrative Divisions (中国现行省市区县乡镇街道 + 港澳台) multi-IME dictionary.

Source: https://github.com/modood/Administrative-divisions-of-China (MIT License)
Extracts:
  - Provinces (省/直辖市/自治区/特别行政区), Cities (地级市/自治州/盟),
    Counties/Districts (区/县/县级市/旗), Townships & Subdistricts (乡/镇/街道),
    plus Hong Kong, Macau & Taiwan districts.
  - Reuses the comprehensive CHINA_PLACE_POLYPHONES table for accurate reading of
    tricky Chinese place names (六安 lu'an, 歙县 she'xian, 番禺 pan'yu, 洪洞 hong'tong,
    铅山 yan'shan, 临朐 lin'qu, 邛崃 qiong'lai, 盱眙 xu'yi, 乐清 yue'qing, 乐亭 lao'ting,
    大城 dai'cheng, 繁峙 fan'shi, 泌阳 bi'yang, 浚县 xun'xian, 单县 shan'xian, 费县 fei'xian,
    莘县 shen'xian, 荥阳 xing'yang, 荥经 ying'jing, 渑池 mian'chi, 犍为 qian'wei, 什邡 shi'fang,
    丽水 li'shui, 台州 tai'zhou, 蚌埠 beng'bu, 砀山 dang'shan, 百色 bai'se, 中牟 zhong'mu, etc.).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from builders.build_02_chgis_places import CHINA_PLACE_POLYPHONES
from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, is_clean_cjk


SKIP_NAMES = {
    "市辖区", "县", "省直辖县级行政区划", "自治区直辖县级行政区划",
    "直辖县级行政区划", "不限", "其他",
}


def extract_divisions(dist_dir: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_place(cat: str, raw: str, weight: float):
        s = (raw or "").strip()
        if not s or s in SKIP_NAMES:
            return
        if not is_clean_cjk(s, 2, 12):
            return
        simp = conv.to_simp(s)
        if not is_clean_cjk(simp, 2, 12):
            return
        trad = conv.to_trad(simp)
        if not is_clean_cjk(trad, 2, 12):
            return
        py = conv.to_pinyin(trad, simp)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight

    def add_with_stem(cat: str, name: str, weight: float, suffixes: tuple[str, ...]):
        add_place(cat, name, weight)
        for suf in suffixes:
            if name.endswith(suf) and len(name) - len(suf) >= 2:
                stem = name[: -len(suf)]
                if stem not in SKIP_NAMES:
                    add_place(cat, stem, round(weight - 0.10, 4))
                break

    # 1. Provinces
    print("1/5 Reading provinces.csv...")
    with open(dist_dir / "provinces.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nm = row["name"].strip()
            add_with_stem("province", nm, 1.40, ("壮族自治区", "回族自治区", "维吾尔自治区", "自治区", "特别行政区", "省", "市"))

    # 2. Cities
    print("2/5 Reading cities.csv...")
    with open(dist_dir / "cities.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nm = row["name"].strip()
            add_with_stem("city", nm, 1.25, ("自治州", "地区", "市", "盟"))

    # 3. Counties & Districts
    print("3/5 Reading areas.csv...")
    with open(dist_dir / "areas.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nm = row["name"].strip()
            add_with_stem("county", nm, 1.00, ("自治县", "自治旗", "林区", "特区", "区", "县", "市", "旗"))

    # 4. Townships & Subdistricts (streets.csv)
    print("4/5 Reading streets.csv (~41k townships & subdistricts)...")
    with open(dist_dir / "streets.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nm = row["name"].strip()
            # Clean verbose "办事处" suffix
            if nm.endswith("街道办事处"):
                nm = nm[:-3]
            elif nm.endswith("办事处") and len(nm) > 4:
                nm = nm[:-3]
            add_with_stem("township", nm, 0.35, ("街道", "地区", "苏木", "镇", "乡"))

    # 5. HK / MO / TW
    print("5/5 Reading HK-MO-TW.json...")
    hmt = dist_dir / "HK-MO-TW.json"
    if hmt.exists():
        data = json.loads(hmt.read_text(encoding="utf-8"))

        def walk_hmt(obj, depth=0):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if is_clean_cjk(k, 2, 10):
                        w = 1.35 if depth == 0 else (1.10 if depth == 1 else 0.85)
                        add_with_stem("hkmotw", k, w, ("特别行政区", "省", "市", "县", "区", "镇", "乡"))
                    walk_hmt(v, depth + 1)
            elif isinstance(obj, list):
                for x in obj:
                    if isinstance(x, str) and is_clean_cjk(x, 2, 10):
                        add_with_stem("hkmotw", x, 0.85, ("区", "镇", "乡"))
                    else:
                        walk_hmt(x, depth + 1)

        walk_hmt(data)

    for k, v in cat_chs.items():
        print(f"  [{k:10s}] chs={len(v)}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #08 China Administrative Divisions multi-IME dictionaries")
    parser.add_argument("--dist-dir", required=True, help="Path to Administrative-divisions-of-China/dist")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=CHINA_PLACE_POLYPHONES)
    cat_chs, cat_cht = extract_divisions(Path(args.dist_dir), conv)

    print("Exporting multi-IME formats for #08 China Admin Divisions...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="china_divisions",
        version=args.version,
        source_desc="Administrative-divisions-of-China (MIT) https://github.com/modood/Administrative-divisions-of-China",
    )
    print("\n=== #08 CHINA DIVISIONS BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
