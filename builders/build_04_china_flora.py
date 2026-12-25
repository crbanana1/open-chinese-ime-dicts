#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #04: Flora of China (《中国植物志》植物物种名录) multi-IME dictionary.

Source: https://github.com/helixcn/plantlist_data (Flora of China / CVH / IUCN China)
Extracts:
  - ~49,000 Chinese vascular plant & bryophyte species names (cnplants_dat.xlsx)
  - Plant family names (family_cn.xlsx) & genus names (genus_cn.xlsx, GENUS_CN_LIU.xlsx)
Weighted by provincial distribution breadth & taxonomic rank, with botanical polyphone fixes.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


BOTANICAL_PHRASE_OVERRIDES: dict[str, list[str]] = {
    "酢漿草": ["cu", "jiang", "cao"], "酢浆草": ["cu", "jiang", "cao"],
    "白朮": ["bai", "zhu"], "白术": ["bai", "zhu"],
    "蒼朮": ["cang", "zhu"], "苍术": ["cang", "zhu"],
    "莪朮": ["e", "zhu"], "莪术": ["e", "zhu"],
    "紫菀": ["zi", "wan"],
    "芫荽": ["yan", "sui"],
    "芫花": ["yuan", "hua"],
    "薺菜": ["ji", "cai"], "荠菜": ["ji", "cai"],
    "荸薺": ["bi", "qi"], "荸荠": ["bi", "qi"],
    "枸杞": ["gou", "qi"],
    "桔梗": ["jie", "geng"],
    "薄荷": ["bo", "he"],
    "人參": ["ren", "shen"], "人参": ["ren", "shen"],
    "黨參": ["dang", "shen"], "党参": ["dang", "shen"],
    "丹參": ["dan", "shen"], "丹参": ["dan", "shen"],
    "沙參": ["sha", "shen"], "沙参": ["sha", "shen"],
    "苦參": ["ku", "shen"], "苦参": ["ku", "shen"],
    "玄參": ["xuan", "shen"], "玄参": ["xuan", "shen"],
    "西洋參": ["xi", "yang", "shen"], "西洋参": ["xi", "yang", "shen"],
    "太子參": ["tai", "zi", "shen"], "太子参": ["tai", "zi", "shen"],
    "蔓菁": ["man", "jing"],
    "茜草": ["qian", "cao"],
    "苔蘚": ["tai", "xian"], "苔藓": ["tai", "xian"],
    "蕁麻": ["qian", "ma"], "荨麻": ["qian", "ma"],
    "重樓": ["chong", "lou"], "重楼": ["chong", "lou"],
    "重瓣": ["chong", "ban"],
    "卷柏": ["juan", "bai"],
    "側柏": ["ce", "bai"], "侧柏": ["ce", "bai"],
    "圓柏": ["yuan", "bai"], "圆柏": ["yuan", "bai"],
    "崖柏": ["ya", "bai"],
    "扁柏": ["bian", "bai"],
    "刺柏": ["ci", "bai"],
    "佛手": ["fo", "shou"],
    "佛甲草": ["fo", "jia", "cao"],
    "佛肚竹": ["fo", "du", "zhu"],
    "車前": ["che", "qian"], "车前": ["che", "qian"],
    "長葉": ["chang", "ye"], "长叶": ["chang", "ye"],
    "長柄": ["chang", "bing"], "长柄": ["chang", "bing"],
    "長梗": ["chang", "geng"], "长梗": ["chang", "geng"],
    "長果": ["chang", "guo"], "长果": ["chang", "guo"],
    "長穗": ["chang", "sui"], "长穗": ["chang", "sui"],
    "長喙": ["chang", "hui"], "长喙": ["chang", "hui"],
    "單葉": ["dan", "ye"], "单叶": ["dan", "ye"],
    "單花": ["dan", "hua"], "单花": ["dan", "hua"],
    "單穗": ["dan", "sui"], "单穗": ["dan", "sui"],
    "單果": ["dan", "guo"], "单果": ["dan", "guo"],
    "單脈": ["dan", "mai"], "单脉": ["dan", "mai"],
    "假葉": ["jia", "ye"], "假叶": ["jia", "ye"],
    "假升麻": ["jia", "sheng", "ma"],
    "假儉草": ["jia", "jian", "cao"], "假俭草": ["jia", "jian", "cao"],
    "六道木": ["liu", "dao", "mu"],
    "天臺": ["tian", "tai"], "天台": ["tian", "tai"],
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "長白": ["chang", "bai"], "长白": ["chang", "bai"],
    "長江": ["chang", "jiang"], "长江": ["chang", "jiang"],
    "黃柏": ["huang", "bo"], "黄柏": ["huang", "bo"],
    "葶藶": ["ting", "li"], "葶苈": ["ting", "li"],
    "菟絲子": ["tu", "si", "zi"], "菟丝子": ["tu", "si", "zi"],
    "葎草": ["lv", "cao"], "葎草": ["lv", "cao"],
    "藜蘆": ["li", "lu"], "藜芦": ["li", "lu"],
}

BOTANICAL_CHAR_OVERRIDES: dict[str, str] = {
    "蓼": "liao",
    "櫟": "li", "栎": "li",
    "槭": "qi",
    "苔": "tai",
    "蘚": "xian", "藓": "xian",
}

TRAILING_PAREN_RE = re.compile(r"\s*[（(\[【][^）)\]】]*[）)\]】]\s*$")


def clean_plant_name(raw) -> str:
    if raw is None:
        return ""
    s = str(raw).strip()
    s = TRAILING_PAREN_RE.sub("", s).strip()
    return s


def extract_flora(pl_dir: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_plant(cat: str, simp_raw: str, weight: float):
        simp = conv.to_simp(simp_raw)
        if not is_clean_cjk(simp, 2, 10):
            return
        trad = conv.to_trad(simp)
        if not is_clean_cjk(trad, 2, 10):
            return
        py = conv.to_pinyin(trad, simp)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight

    # 1. Plant families (family_cn.xlsx)
    print("1/3 Reading family_cn.xlsx...")
    wb = openpyxl.load_workbook(pl_dir / "family_cn.xlsx", read_only=True)
    for idx, row in enumerate(wb.active.iter_rows(values_only=True)):
        if idx == 0:
            continue
        name = clean_plant_name(row[0] if row else None)
        if is_clean_cjk(name, 2, 8):
            add_plant("family", name, 1.15)
    wb.close()

    # 2. Plant genera (genus_cn.xlsx + GENUS_CN_LIU.xlsx)
    print("2/3 Reading genus_cn.xlsx & GENUS_CN_LIU.xlsx...")
    for fn, col_idx in [("genus_cn.xlsx", 0), ("GENUS_CN_LIU.xlsx", 2)]:
        p = pl_dir / fn
        if not p.exists():
            continue
        wb = openpyxl.load_workbook(p, read_only=True)
        for idx, row in enumerate(wb.active.iter_rows(values_only=True)):
            if idx == 0 or not row or len(row) <= col_idx:
                continue
            name = clean_plant_name(row[col_idx])
            if is_clean_cjk(name, 2, 8):
                add_plant("genus", name, 0.75)
        wb.close()

    # 3. Plant species (cnplants_dat.xlsx)
    print("3/3 Reading cnplants_dat.xlsx (~49k species)...")
    wb = openpyxl.load_workbook(pl_dir / "cnplants_dat.xlsx", read_only=True)
    ws = wb.active
    header = None
    for idx, row in enumerate(ws.iter_rows(values_only=True)):
        if idx == 0:
            header = [str(x).strip() if x is not None else "" for x in row]
            continue
        if not row:
            continue
        sp_cn = clean_plant_name(row[0])
        gen_cn = clean_plant_name(row[5]) if len(row) > 5 else ""
        fam_cn = clean_plant_name(row[7]) if len(row) > 7 else ""
        prov = str(row[13]).strip() if len(row) > 13 and row[13] else ""
        # Weight by provincial distribution count (widespread species rank higher)
        n_prov = len([x for x in re.split(r"[,，、;\s]+", prov) if x]) if prov else 0

        if is_clean_cjk(fam_cn, 2, 8):
            add_plant("family", fam_cn, 1.15)
        if is_clean_cjk(gen_cn, 2, 8):
            add_plant("genus", gen_cn, 0.80)
        if is_clean_cjk(sp_cn, 2, 10):
            if sp_cn.endswith("科"):
                add_plant("family", sp_cn, 1.10)
            elif sp_cn.endswith("属"):
                add_plant("genus", sp_cn, 0.75)
            else:
                # Shorter classic plant names (2-4 chars) + wider provincial reach get higher weight
                score = 2.0 + n_prov * 3.0 + (8.0 if len(sp_cn) <= 3 else (3.0 if len(sp_cn) <= 5 else 0.0))
                w = compute_log_weight(score, max_ref=100.0, floor=-0.55, ceil=1.30)
                add_plant("species", sp_cn, w)
    wb.close()

    print(f"   Extracted families={len(cat_chs['family'])}, genera={len(cat_chs['genus'])}, species={len(cat_chs['species'])}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #04 Flora of China multi-IME dictionaries")
    parser.add_argument("--flora-dir", required=True, help="Path to cloned plantlist_data repo")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(
        phrase_overrides=BOTANICAL_PHRASE_OVERRIDES,
        char_overrides_when_trad=BOTANICAL_CHAR_OVERRIDES,
    )
    cat_chs, cat_cht = extract_flora(Path(args.flora_dir), conv)

    print("Exporting multi-IME formats for #04 China Flora...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="china_flora",
        version=args.version,
        source_desc="Flora of China / plantlist_data https://github.com/helixcn/plantlist_data",
    )
    print("\n=== #04 CHINA FLORA BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
