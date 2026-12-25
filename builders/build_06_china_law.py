#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #06: China Laws, Criminal Offenses & Legal Terminology multi-IME dictionary.

Sources:
  - LawRefBook/Laws (National People's Congress open statutory database)
  - ImCa0/just-laws (PRC Criminal Law offenses catalog)
  - thunlp/THUOCL (THUOCL_law legal terminology with corpus frequency, MIT)
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


LAW_PHRASE_OVERRIDES: dict[str, list[str]] = {
    "沒收": ["mo", "shou"], "没收": ["mo", "shou"],
    "調解": ["tiao", "jie"], "调解": ["tiao", "jie"],
    "重婚": ["chong", "hun"],
    "重審": ["chong", "shen"], "重审": ["chong", "shen"],
    "重複": ["chong", "fu"], "重复": ["chong", "fu"],
    "重判": ["zhong", "pan"],
    "重傷": ["zhong", "shang"], "重伤": ["zhong", "shang"],
    "重罪": ["zhong", "zui"],
    "假釋": ["jia", "shi"], "假释": ["jia", "shi"],
    "行賄": ["xing", "hui"], "行贿": ["xing", "hui"],
    "行政": ["xing", "zheng"],
    "執行": ["zhi", "xing"], "执行": ["zhi", "xing"],
    "數罪並罰": ["shu", "zui", "bing", "fa"], "数罪并罚": ["shu", "zui", "bing", "fa"],
    "量刑": ["liang", "xing"],
    "彈劾": ["tan", "he"], "弹劾": ["tan", "he"],
    "逮捕": ["dai", "bu"],
    "供述": ["gong", "shu"],
    "口供": ["kou", "gong"],
    "串供": ["chuan", "gong"],
    "翻供": ["fan", "gong"],
    "給付": ["ji", "fu"], "给付": ["ji", "fu"],
    "查封": ["cha", "feng"],
    "徇私枉法": ["xun", "si", "wang", "fa"],
    "會計": ["kuai", "ji"], "会计": ["kuai", "ji"],
    "銀行": ["yin", "hang"], "银行": ["yin", "hang"],
    "證券": ["zheng", "quan"], "证券": ["zheng", "quan"],
    "債券": ["zhai", "quan"], "债券": ["zhai", "quan"],
    "票據": ["piao", "ju"], "票据": ["piao", "ju"],
    "遺囑": ["yi", "zhu"], "遗嘱": ["yi", "zhu"],
    "贍養": ["shan", "yang"], "赡养": ["shan", "yang"],
    "撫養": ["fu", "yang"], "抚养": ["fu", "yang"],
    "扶養": ["fu", "yang"], "扶养": ["fu", "yang"],
    "監護": ["jian", "hu"], "监护": ["jian", "hu"],
    "質押": ["zhi", "ya"], "质押": ["zhi", "ya"],
    "留置": ["liu", "zhi"],
    "抵銷": ["di", "xiao"], "抵销": ["di", "xiao"],
    "撤銷": ["che", "xiao"], "撤销": ["che", "xiao"],
    "豁免": ["huo", "mian"],
    "傳喚": ["chuan", "huan"], "传唤": ["chuan", "huan"],
    "拘傳": ["ju", "chuan"], "拘传": ["ju", "chuan"],
    "傳票": ["chuan", "piao"], "传票": ["chuan", "piao"],
    "抗訴": ["kang", "su"], "抗诉": ["kang", "su"],
    "公訴": ["gong", "su"], "公诉": ["gong", "su"],
    "自訴": ["zi", "su"], "自诉": ["zi", "su"],
    "裁定": ["cai", "ding"],
    "調取": ["diao", "qu"], "调取": ["diao", "qu"],
    "調查": ["diao", "cha"], "调查": ["diao", "cha"],
    "緩刑": ["huan", "xing"], "缓刑": ["huan", "xing"],
    "累犯": ["lei", "fan"],
    "從犯": ["cong", "fan"], "从犯": ["cong", "fan"],
    "從輕": ["cong", "qing"], "从轻": ["cong", "qing"],
    "從重": ["cong", "zhong"], "从重": ["cong", "zhong"],
    "教唆": ["jiao", "suo"],
    "脅從": ["xie", "cong"], "胁从": ["xie", "cong"],
    "猥褻": ["wei", "xie"], "猥亵": ["wei", "xie"],
    "賄賂": ["hui", "lu"], "贿赂": ["hui", "lu"],
    "走私": ["zou", "si"],
    "洗錢": ["xi", "qian"], "洗钱": ["xi", "qian"],
    "瀆職": ["du", "zhi"], "渎职": ["du", "zhi"],
    "誣告": ["wu", "gao"], "诬告": ["wu", "gao"],
    "偽證": ["wei", "zheng"], "伪证": ["wei", "zheng"],
    "包庇": ["bao", "bi"],
    "窩藏": ["wo", "cang"], "窝藏": ["wo", "cang"],
    "贓物": ["zang", "wu"], "赃物": ["zang", "wu"],
    "追繳": ["zhui", "jiao"], "追缴": ["zhui", "jiao"],
    "發還": ["fa", "huan"], "发还": ["fa", "huan"],
    "發回重審": ["fa", "hui", "chong", "shen"], "发回重审": ["fa", "hui", "chong", "shen"],
}

TRAILING_PAREN_RE = re.compile(r"\s*[（(\[【][^）)\]】]*[）)\]】]\s*$")


def extract_law(laws_db: Path, offenses_json: Path, thuocl_law: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_term(cat: str, raw: str, weight: float):
        s = TRAILING_PAREN_RE.sub("", (raw or "").strip()).strip("《》")
        if not is_clean_cjk(s, 2, 16):
            return
        simp = conv.to_simp(s)
        if not is_clean_cjk(simp, 2, 16):
            return
        trad = conv.to_trad(simp)
        if not is_clean_cjk(trad, 2, 16):
            return
        py = conv.to_pinyin(trad, simp)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight

    # 1. LawRefBook/Laws db.sqlite3 (all PRC statutes & regulations)
    print("1/3 Extracting PRC statutes from LawRefBook/Laws...")
    conn = sqlite3.connect(laws_db)
    cur = conn.cursor()
    statute_cnt = 0
    for level, name in cur.execute("SELECT level, name FROM law WHERE name IS NOT NULL"):
        name = TRAILING_PAREN_RE.sub("", name.strip())
        if not name:
            continue
        is_top_law = (level in ("宪法", "法律"))
        w = 1.35 if is_top_law else 0.90
        if is_clean_cjk(name, 2, 16):
            add_term("statute", name, w)
            statute_cnt += 1
        # Also add concise name without leading 中华人民共和国
        if name.startswith("中华人民共和国"):
            short = name[7:]
            if is_clean_cjk(short, 2, 14):
                add_term("statute", short, round(min(1.45, w + 0.05), 4))
                statute_cnt += 1
        elif is_top_law and not name.startswith("全国人民代表大会"):
            full = "中华人民共和国" + name
            if is_clean_cjk(full, 6, 16):
                add_term("statute", full, round(w - 0.15, 4))
    conn.close()
    print(f"   Statutes processed: {statute_cnt}, unique_chs={len(cat_chs['statute'])}")

    # 2. ImCa0/just-laws criminal offenses (all PRC Criminal Law offenses)
    print("2/3 Extracting PRC Criminal Law offenses from just-laws...")
    off_data = json.loads(offenses_json.read_text(encoding="utf-8"))
    offenses: set[str] = set()

    def walk_offenses(obj):
        if isinstance(obj, dict):
            nm = obj.get("name")
            if isinstance(nm, str) and nm.endswith("罪"):
                offenses.add(nm.strip())
            for v in obj.values():
                walk_offenses(v)
        elif isinstance(obj, list):
            for x in obj:
                walk_offenses(x)

    walk_offenses(off_data)
    for off in offenses:
        # Handle slash/comma combined offenses cleanly
        for part in re.split(r"[、，,/／]", off):
            part = part.strip()
            if not part:
                continue
            if not part.endswith("罪") and len(part) >= 2:
                part = part + "罪"
            if is_clean_cjk(part, 3, 16):
                add_term("offense", part, 1.30)
    print(f"   Criminal offenses extracted: {len(cat_chs['offense'])}")

    # 3. THUOCL_law legal terminology (with real DF weights)
    print("3/3 Extracting legal terminology from THUOCL_law.txt...")
    if thuocl_law.exists():
        for line in thuocl_law.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.strip().split()
            if not parts:
                continue
            word = parts[0]
            df = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 1
            if is_clean_cjk(word, 2, 12):
                w = compute_log_weight(df, max_ref=100000.0, floor=-0.55, ceil=1.35)
                add_term("term", word, w)
    print(f"   Legal terms extracted: {len(cat_chs['term'])}")

    # Ensure core foundational PRC statutes & legal concepts are present with top weight
    core_law_terms = [
        ("statute", "中华人民共和国民法典"), ("statute", "民法典"), ("statute", "中华人民共和国刑法"), ("statute", "刑法"),
        ("statute", "中华人民共和国宪法"), ("statute", "宪法"), ("statute", "刑事诉讼法"), ("statute", "民事诉讼法"),
        ("statute", "行政诉讼法"), ("statute", "公司法"), ("statute", "劳动合同法"), ("statute", "个人信息保护法"),
        ("statute", "数据安全法"), ("statute", "网络安全法"), ("statute", "治安管理处罚法"), ("statute", "反垄断法"),
        ("term", "调解"), ("term", "调解书"), ("term", "数罪并罚"), ("term", "假释"), ("term", "缓刑"), ("term", "减刑"),
        ("term", "弹劾"), ("term", "没收财产"), ("term", "无罪推定"), ("term", "善意取得"), ("term", "不当得利"),
        ("term", "缔约过失"), ("term", "表见代理"), ("term", "取保候审"), ("term", "监视居住"), ("term", "认罪认罚"),
        ("term", "诉讼时效"), ("term", "管辖权异议"), ("term", "行政复议"), ("term", "国家赔偿"), ("term", "发回重审"),
        ("offense", "重婚罪"), ("offense", "帮信罪"), ("offense", "危险驾驶罪"), ("offense", "寻衅滋事罪"),
    ]
    for c, t in core_law_terms:
        add_term(c, t, 1.40)

    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #06 China Laws & Legal Terminology dictionaries")
    parser.add_argument("--laws-db", required=True, help="Path to LawRefBook/Laws db.sqlite3")
    parser.add_argument("--offenses-json", required=True, help="Path to just-laws criminal-offenses/timeline.json")
    parser.add_argument("--thuocl-law", required=True, help="Path to THUOCL_law.txt")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=LAW_PHRASE_OVERRIDES)
    cat_chs, cat_cht = extract_law(
        Path(args.laws_db), Path(args.offenses_json), Path(args.thuocl_law), conv
    )

    print("Exporting multi-IME formats for #06 China Law...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="china_law",
        version=args.version,
        source_desc="LawRefBook/Laws + ImCa0/just-laws + thunlp/THUOCL (MIT)",
    )
    print("\n=== #06 CHINA LAW BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
