#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #07: Tsinghua Open Chinese Lexicon (THUOCL 11-domain professional dictionaries).

Source: https://github.com/thunlp/THUOCL (MIT License)
Domains (11): IT, animal, caijing (finance), car, chengyu (idioms), diming (places),
              food, law, lishimingren (historical figures), medical, poem.
Exports both the full combined multi-IME bundle and a per-domain Fcitx5 + Rime zip.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes, export_rime_yaml, write_and_compile_fcitx5
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


THUOCL_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # IT / 计算机
    "調度": ["diao", "du"], "调度": ["diao", "du"],
    "回調": ["hui", "diao"], "回调": ["hui", "diao"],
    "調試": ["tiao", "shi"], "调试": ["tiao", "shi"],
    "調優": ["tiao", "you"], "调优": ["tiao", "you"],
    "校驗": ["jiao", "yan"], "校验": ["jiao", "yan"],
    "校準": ["jiao", "zhun"], "校准": ["jiao", "zhun"],
    "校對": ["jiao", "dui"], "校对": ["jiao", "dui"],
    "重載": ["chong", "zai"], "重载": ["chong", "zai"],
    "重試": ["chong", "shi"], "重试": ["chong", "shi"],
    "重構": ["chong", "gou"], "重构": ["chong", "gou"],
    "重放": ["chong", "fang"],
    "重定向": ["chong", "ding", "xiang"],
    "重傳": ["chong", "chuan"], "重传": ["chong", "chuan"],
    "重入": ["chong", "ru"],
    "阻塞": ["zu", "se"],
    # 财经 / 法律
    "銀行": ["yin", "hang"], "银行": ["yin", "hang"],
    "央行": ["yang", "hang"],
    "投行": ["tou", "hang"],
    "商行": ["shang", "hang"],
    "行長": ["hang", "zhang"], "行长": ["hang", "zhang"],
    "行業": ["hang", "ye"], "行业": ["hang", "ye"],
    "會計": ["kuai", "ji"], "会计": ["kuai", "ji"],
    "證券": ["zheng", "quan"], "证券": ["zheng", "quan"],
    "債券": ["zhai", "quan"], "债券": ["zhai", "quan"],
    "沒收": ["mo", "shou"], "没收": ["mo", "shou"],
    "調解": ["tiao", "jie"], "调解": ["tiao", "jie"],
    "調倉": ["tiao", "cang"], "调仓": ["tiao", "cang"],
    "供給": ["gong", "ji"], "供给": ["gong", "ji"],
    "補給": ["bu", "ji"], "补给": ["bu", "ji"],
    "給付": ["ji", "fu"], "给付": ["ji", "fu"],
    "自給自足": ["zi", "ji", "zi", "zu"], "自给自足": ["zi", "ji", "zi", "zu"],
    # 医学 / 植物 / 饮食
    "薄荷": ["bo", "he"],
    "白術": ["bai", "zhu"], "白术": ["bai", "zhu"],
    "蒼術": ["cang", "zhu"], "苍术": ["cang", "zhu"],
    "阿膠": ["e", "jiao"], "阿胶": ["e", "jiao"],
    "桔梗": ["jie", "geng"],
    "人參": ["ren", "shen"], "人参": ["ren", "shen"],
    "黨參": ["dang", "shen"], "党参": ["dang", "shen"],
    "丹參": ["dan", "shen"], "丹参": ["dan", "shen"],
    "枸杞": ["gou", "qi"],
    "芫荽": ["yan", "sui"],
    "薺菜": ["ji", "cai"], "荠菜": ["ji", "cai"],
    "荸薺": ["bi", "qi"], "荸荠": ["bi", "qi"],
    "血泊": ["xue", "po"],
    "湖泊": ["hu", "po"],
    "停泊": ["ting", "bo"],
    # 历史 / 地名 / 成语
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "番禺": ["pan", "yu"],
    "六安": ["lu", "an"],
    "歙縣": ["she", "xian"], "歙县": ["she", "xian"],
    "洪洞": ["hong", "tong"],
    "長孫": ["zhang", "sun"], "长孙": ["zhang", "sun"],
    "尉遲": ["yu", "chi"], "尉迟": ["yu", "chi"],
    "單于": ["chan", "yu"], "单于": ["chan", "yu"],
    "參差": ["cen", "ci"], "参差": ["cen", "ci"],
    "窈窕": ["yao", "tiao"],
    "重陽": ["chong", "yang"], "重阳": ["chong", "yang"],
    "水調歌頭": ["shui", "diao", "ge", "tou"], "水调歌头": ["shui", "diao", "ge", "tou"],
    "樂府": ["yue", "fu"], "乐府": ["yue", "fu"],
}

DOMAIN_FILES = {
    "IT": "THUOCL_IT.txt",
    "animal": "THUOCL_animal.txt",
    "caijing": "THUOCL_caijing.txt",
    "car": "THUOCL_car.txt",
    "chengyu": "THUOCL_chengyu.txt",
    "diming": "THUOCL_diming.txt",
    "food": "THUOCL_food.txt",
    "law": "THUOCL_law.txt",
    "lishimingren": "THUOCL_lishimingren.txt",
    "medical": "THUOCL_medical.txt",
    "poem": "THUOCL_poem.txt",
}


def extract_thuocl(data_dir: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    for domain, fname in DOMAIN_FILES.items():
        p = data_dir / fname
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.strip().split()
            if not parts:
                continue
            word = parts[0].strip()
            df = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 1
            if not is_clean_cjk(word, 2, 10):
                continue
            simp = conv.to_simp(word)
            if not is_clean_cjk(simp, 2, 10):
                continue
            trad = conv.to_trad(simp)
            if not is_clean_cjk(trad, 2, 10):
                continue
            py = conv.to_pinyin(trad, simp)
            if not py:
                continue
            w = compute_log_weight(df, max_ref=200000.0, floor=-0.65, ceil=1.40)
            if w > cat_chs[domain].get((simp, py), -999.0):
                cat_chs[domain][(simp, py)] = w
            if w > cat_cht[domain].get((trad, py), -999.0):
                cat_cht[domain][(trad, py)] = w
        print(f"  [{domain:14s}] chs={len(cat_chs[domain]):6d}")

    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #07 THUOCL 11-domain multi-IME dictionaries")
    parser.add_argument("--thuocl-dir", required=True, help="Path to THUOCL/data directory")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=THUOCL_PHRASE_OVERRIDES)
    cat_chs, cat_cht = extract_thuocl(Path(args.thuocl_dir), conv)

    out_dir = Path(args.out_dir)
    print("Exporting combined multi-IME formats for #07 THUOCL...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=out_dir,
        prefix="thuocl",
        version=args.version,
        source_desc="THUOCL - Tsinghua Open Chinese Lexicon (MIT) https://github.com/thunlp/THUOCL",
    )

    # Also package per-domain Fcitx5 (.dict) + Rime (.dict.yaml) zip so users can import individual industries!
    tmp_dir = out_dir / "_tmp_domains"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    dom_zip = out_dir / "others/thuocl_by_domain_fcitx5_rime.zip"
    with zipfile.ZipFile(dom_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for domain in sorted(cat_chs.keys()):
            d_txt = tmp_dir / f"thuocl_{domain}_chs.txt"
            d_dict = tmp_dir / f"thuocl_{domain}_chs.dict"
            d_yaml = tmp_dir / f"thuocl_{domain}_chs.dict.yaml"
            write_and_compile_fcitx5(cat_chs[domain], d_txt, d_dict)
            export_rime_yaml(
                cat_chs[domain], d_yaml, f"thuocl_{domain}_chs", args.version,
                f"THUOCL {domain} (MIT) https://github.com/thunlp/THUOCL",
            )
            zf.write(d_dict, arcname=f"fcitx5/thuocl_{domain}_chs.dict")
            zf.write(d_yaml, arcname=f"rime/thuocl_{domain}_chs.dict.yaml")
            d_txt.unlink()
            d_dict.unlink()
            d_yaml.unlink()
    tmp_dir.rmdir()
    print(f"Exported per-domain Fcitx5+Rime bundle: {dom_zip.name} ({dom_zip.stat().st_size/1024/1024:.2f} MB)")

    print("\n=== #07 THUOCL BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
