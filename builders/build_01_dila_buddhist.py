#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #01: DILA Buddhist Studies Authority Databases multi-IME dictionary.

Source: Dharma Drum Institute of Liberal Arts (法鼓文理學院)
        https://github.com/DILA-edu/Authority-Databases (CC BY-SA 3.0)
Extracts:
  - Buddhist historical persons, patriarchs, translators & monastic titles (Person Authority)
  - Buddhist monasteries, sacred mountains, ancient kingdoms & sites (Place Authority)
  - Chinese Buddhist Canon / Tripitaka scripture titles (Catalog Authority)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


TEI_NS = "{http://www.tei-c.org/ns/1.0}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"

# Comprehensive Buddhist & historical polyphonic phrase overrides
BUDDHIST_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # 般若
    "般若": ["bo", "re"],
    # 南無
    "南無": ["na", "mo"], "南无": ["na", "mo"],
    # 阿 (Sanskrit transliterations -> a, not e)
    "阿彌陀": ["a", "mi", "tuo"], "阿弥陀": ["a", "mi", "tuo"],
    "阿難": ["a", "nan"], "阿难": ["a", "nan"],
    "阿羅漢": ["a", "luo", "han"], "阿罗汉": ["a", "luo", "han"],
    "阿含": ["a", "han"],
    "阿育": ["a", "yu"],
    "阿闍梨": ["a", "she", "li"], "阿阇梨": ["a", "she", "li"],
    "阿闍世": ["a", "she", "shi"], "阿阇世": ["a", "she", "shi"],
    "阿賴耶": ["a", "lai", "ye"], "阿赖耶": ["a", "lai", "ye"],
    "阿耨": ["a", "nou"],
    "阿鼻": ["a", "bi"],
    "阿修羅": ["a", "xiu", "luo"], "阿修罗": ["a", "xiu", "luo"],
    "阿毘": ["a", "pi"], "阿毗": ["a", "pi"],
    "阿僧祇": ["a", "seng", "qi"],
    "阿蘭若": ["a", "lan", "ruo"], "阿兰若": ["a", "lan", "ruo"],
    "阿閦": ["a", "chu"], "阿𫠜": ["a", "chu"],
    "阿那律": ["a", "na", "lv"],
    "阿私陀": ["a", "si", "tuo"],
    "阿若": ["a", "ruo"],
    "阿伽": ["a", "qie"],
    "阿梨": ["a", "li"],
    "阿吒": ["a", "zha"],
    "阿迦": ["a", "jia"],
    "阿跋": ["a", "ba"],
    "阿育王": ["a", "yu", "wang"],
    # 伽 (qie)
    "伽藍": ["qie", "lan"], "伽蓝": ["qie", "lan"],
    "僧伽": ["seng", "qie"],
    "楞伽": ["leng", "qie"],
    "那伽": ["na", "qie"],
    "頻伽": ["pin", "qie"], "频伽": ["pin", "qie"],
    "摩睺羅伽": ["mo", "hou", "luo", "qie"], "摩睺罗伽": ["mo", "hou", "luo", "qie"],
    "瑜伽": ["yu", "qie"],
    # 梵唄
    "梵唄": ["fan", "bai"], "梵呗": ["fan", "bai"],
    # 藏 (zang)
    "地藏": ["di", "zang"],
    "大藏": ["da", "zang"],
    "藏經": ["zang", "jing"], "藏经": ["zang", "jing"],
    "三藏": ["san", "zang"],
    "經藏": ["jing", "zang"], "经藏": ["jing", "zang"],
    "律藏": ["lv", "zang"],
    "論藏": ["lun", "zang"], "论藏": ["lun", "zang"],
    "如來藏": ["ru", "lai", "zang"], "如来藏": ["ru", "lai", "zang"],
    "藏識": ["zang", "shi"], "藏识": ["zang", "shi"],
    "寶藏": ["bao", "zang"], "宝藏": ["bao", "zang"],
    "法藏": ["fa", "zang"],
    "龍藏": ["long", "zang"], "龙藏": ["long", "zang"],
    "續藏": ["xu", "zang"], "续藏": ["xu", "zang"],
    "嘉興藏": ["jia", "xing", "zang"], "嘉兴藏": ["jia", "xing", "zang"],
    "大正藏": ["da", "zheng", "zang"],
    "乾隆藏": ["qian", "long", "zang"],
    "金藏": ["jin", "zang"],
    "正藏": ["zheng", "zang"],
    "密藏": ["mi", "zang"],
    # 禪那 / 祇 / 給孤獨 / 羅什 / 闍
    "禪那": ["chan", "na"], "禅那": ["chan", "na"],
    "祇園": ["qi", "yuan"], "祇园": ["qi", "yuan"],
    "祇樹": ["qi", "shu"], "祇树": ["qi", "shu"],
    "祇陀": ["qi", "tuo"],
    "祇洹": ["qi", "huan"],
    "給孤獨": ["ji", "gu", "du"], "给孤独": ["ji", "gu", "du"],
    "鳩摩羅什": ["jiu", "mo", "luo", "shi"], "鸠摩罗什": ["jiu", "mo", "luo", "shi"],
    "羅什": ["luo", "shi"], "罗什": ["luo", "shi"],
    "闍梨": ["she", "li"], "阇梨": ["she", "li"],
    "闍維": ["she", "wei"], "阇维": ["she", "wei"],
    "闍那": ["she", "na"], "阇那": ["she", "na"],
    # 乘 (cheng)
    "大乘": ["da", "cheng"],
    "小乘": ["xiao", "cheng"],
    "三乘": ["san", "cheng"],
    "一乘": ["yi", "cheng"],
    "二乘": ["er", "cheng"],
    "五乘": ["wu", "cheng"],
    "最上乘": ["zui", "shang", "cheng"],
    "金剛乘": ["jin", "gang", "cheng"], "金刚乘": ["jin", "gang", "cheng"],
    "密乘": ["mi", "cheng"],
    # 摩訶 / 行 / 乾闥婆 / 說 / 樂 / 重
    "摩訶": ["mo", "he"], "摩诃": ["mo", "he"],
    "行者": ["xing", "zhe"],
    "苦行": ["ku", "xing"],
    "修行": ["xiu", "xing"],
    "梵行": ["fan", "xing"],
    "菩薩行": ["pu", "sa", "xing"], "菩萨行": ["pu", "sa", "xing"],
    "頭陀行": ["tou", "tuo", "xing"], "头陀行": ["tou", "tuo", "xing"],
    "難行": ["nan", "xing"], "难行": ["nan", "xing"],
    "易行": ["yi", "xing"],
    "乾闥婆": ["qian", "ta", "po"], "乾闼婆": ["qian", "ta", "po"],
    "佛說": ["fo", "shuo"], "佛说": ["fo", "shuo"],
    "所說": ["suo", "shuo"], "所说": ["suo", "shuo"],
    "極樂": ["ji", "le"], "极乐": ["ji", "le"],
    "安樂": ["an", "le"], "安乐": ["an", "le"],
    "法樂": ["fa", "le"], "法乐": ["fa", "le"],
    "常樂": ["chang", "le"], "常乐": ["chang", "le"],
    "樂邦": ["le", "bang"], "乐邦": ["le", "bang"],
    "重譯": ["chong", "yi"], "重译": ["chong", "yi"],
    "重刻": ["chong", "ke"],
    "重修": ["chong", "xiu"],
    "重編": ["chong", "bian"], "重编": ["chong", "bian"],
    "傳燈": ["chuan", "deng"], "传灯": ["chuan", "deng"],
    # 佛教名山/宗派/古地名異讀
    "天臺": ["tian", "tai"], "天台": ["tian", "tai"],
    "溈仰": ["wei", "yang"], "沩仰": ["wei", "yang"],
    "溈山": ["wei", "shan"], "沩山": ["wei", "shan"],
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "番禺": ["pan", "yu"],
    "龜茲": ["qiu", "ci"], "龟兹": ["qiu", "ci"],
    "吐蕃": ["tu", "bo"],
    "六安": ["lu", "an"],
    "六合": ["lu", "he"],
    "歙縣": ["she", "xian"], "歙县": ["she", "xian"],
    "歙州": ["she", "zhou"],
    "長安": ["chang", "an"], "长安": ["chang", "an"],
    "長沙": ["chang", "sha"], "长沙": ["chang", "sha"],
    "單縣": ["shan", "xian"], "单县": ["shan", "xian"],
    "洪洞": ["hong", "tong"],
    "大宛": ["da", "yuan"],
    "身毒": ["yuan", "du"],
    "月氏": ["rou", "zhi"],
    "大月氏": ["da", "rou", "zhi"],
    "貞觀": ["zhen", "guan"], "贞观": ["zhen", "guan"],
    "智顗": ["zhi", "yi"],
    "玄奘": ["xuan", "zang"],
    "鳩摩羅": ["jiu", "mo", "luo"], "鸠摩罗": ["jiu", "mo", "luo"],
    "菩提達摩": ["pu", "ti", "da", "mo"], "菩提达摩": ["pu", "ti", "da", "mo"],
    "菩提薩埵": ["pu", "ti", "sa", "duo"], "菩提萨埵": ["pu", "ti", "sa", "duo"],
    "不空": ["bu", "kong"],
    "善無畏": ["shan", "wu", "wei"], "善无畏": ["shan", "wu", "wei"],
    "金剛智": ["jin", "gang", "zhi"], "金刚智": ["jin", "gang", "zhi"],
    "一葉觀音": ["yi", "ye", "guan", "yin"], "一叶观音": ["yi", "ye", "guan", "yin"],
    "高僧傳": ["gao", "seng", "zhuan"], "高僧传": ["gao", "seng", "zhuan"],
    "比丘尼傳": ["bi", "qiu", "ni", "zhuan"], "比丘尼传": ["bi", "qiu", "ni", "zhuan"],
    "往生傳": ["wang", "sheng", "zhuan"], "往生传": ["wang", "sheng", "zhuan"],
    "居士傳": ["ju", "shi", "zhuan"], "居士传": ["ju", "shi", "zhuan"],
    "牟尼": ["mou", "ni"],
    "釋迦牟尼": ["shi", "jia", "mou", "ni"], "释迦牟尼": ["shi", "jia", "mou", "ni"],
    "維摩詰": ["wei", "mo", "jie"], "维摩诘": ["wei", "mo", "jie"],
    "彷彿": ["fang", "fu"], "仿佛": ["fang", "fu"], "彷佛": ["fang", "fu"],
    "華藏": ["hua", "zang"], "华藏": ["hua", "zang"],
    "佛藏": ["fo", "zang"],
    "海藏": ["hai", "zang"],
    "義藏": ["yi", "zang"], "义藏": ["yi", "zang"],
    "藏傳": ["zang", "chuan"], "藏传": ["zang", "chuan"],
    "藏密": ["zang", "mi"],
}

# Buddhist character-level default readings (applied before phrase overrides like 仿佛)
BUDDHIST_CHAR_OVERRIDES: dict[str, str] = {
    "佛": "fo",
    "伽": "qie",
    "剎": "cha",
    "刹": "cha",
    "詰": "jie",
    "诘": "jie",
}

# Dual-reading entries where both traditional & modern readings are widely typed
DUAL_READINGS: dict[str, list[str]] = {
    "阿彌陀佛": ["e'mi'tuo'fo"],
    "阿彌陀經": ["e'mi'tuo'jing"],
    "瑜伽師地論": ["yu'jia'shi'di'lun"],
    "大乘起信論": ["da'sheng'qi'xin'lun"],
}

BAD_SUBSTRS = ("未詳", "未知", "某", "失名", "佚名", "不詳", "無名", "待考", "缺失", "不載", "無考", "詳址")
BAD_CATALOG_RE = re.compile(
    r"(徵稿啟事|編輯說明|凡例|序言|目錄|勘誤|附錄|前言|後記|出版說明|校勘記|索引|第[一二三四五六七八九十百\d]+[輯冊册部]|補編|總目)"
)
TRAILING_PAREN_RE = re.compile(r"\s*[（(\[【][^）)\]】]*[）)\]】]\s*$")
VOL_SUFFIX_RE = re.compile(r"[:：]?\s*[一二三四五六七八九十百千萬零〇兩两\d]*\s*卷.*$")
BUDDHIST_PLACE_SUFFIXES = (
    "寺", "廟", "庙", "庵", "菴", "院", "塔", "山", "洞", "窟", "林", "園", "园",
    "國", "国", "城", "村", "精舍", "道場", "道场", "蘭若", "兰若", "石窟", "浮圖",
    "浮图", "祖庭", "講堂", "讲堂", "宮", "宫", "觀", "观", "堂", "閣", "阁", "祠",
    "州", "府", "縣", "县", "郡", "道", "路", "江", "河", "湖", "溪", "峰", "嶺", "岭",
)


def clean_name(raw: str | None) -> str:
    if not raw:
        return ""
    s = raw.strip()
    s = TRAILING_PAREN_RE.sub("", s).strip()
    s = s.strip("《》〈〉「」『』[]【】")
    return s


def post_fix_buddhist(trad: str, simp: str, syls: list[str], locked: list[bool]):
    # Trailing 傳/传 in biography titles reads "zhuan"
    if trad.endswith("傳") and not locked[-1] and not trad.endswith(("流傳", "相傳", "心傳", "薪傳", "單傳")):
        syls[-1] = "zhuan"
    # Leading 阿 in 3-4 char Buddhist names (e.g., 阿難陀, 阿提目多) -> a
    if trad.startswith("阿") and not locked[0] and len(trad) >= 3 and syls[0] == "e":
        syls[0] = "a"


def extract_dila(dila_root: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_term(cat: str, trad: str, weight: float):
        if not is_clean_cjk(trad, 2, 12):
            return
        if trad.endswith("氏") or any(b in trad for b in BAD_SUBSTRS):
            return
        simp = conv.to_simp(trad)
        if not is_clean_cjk(simp, 2, 12):
            return
        py = conv.to_pinyin(trad, simp, extra_post_fn=post_fix_buddhist)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight

        # Optional secondary well-known reading (slightly lower weight)
        for alt_py in DUAL_READINGS.get(trad, []):
            w2 = round(weight - 0.15, 4)
            if w2 > cat_chs[cat].get((simp, alt_py), -999.0):
                cat_chs[cat][(simp, alt_py)] = w2
            if w2 > cat_cht[cat].get((trad, alt_py), -999.0):
                cat_cht[cat][(trad, alt_py)] = w2

    # 1. Person Authority
    print("1/3 Parsing Buddhist_Studies_Person_Authority.xml...")
    person_xml = dila_root / "authority_person/Buddhist_Studies_Person_Authority.xml"
    p_kept = 0
    alt_kept = 0
    for _, elem in ET.iterparse(person_xml, events=("end",)):
        if elem.tag != f"{TEI_NS}person":
            continue
        bibls = len(elem.findall(f".//{TEI_NS}bibl"))
        has_concise = False
        is_monk = False
        for note in elem.findall(f"{TEI_NS}note"):
            nt = note.attrib.get("type", "")
            if nt == "concise" and (note.text or "").strip():
                has_concise = True
            elif nt == "monk" and (note.text or "").strip() == "是":
                is_monk = True

        main_names: list[str] = []
        alt_names: list[str] = []
        for pn in elem.findall(f"{TEI_NS}persName"):
            lang = pn.attrib.get(XML_LANG, "")
            if lang and not lang.startswith("zho"):
                continue
            txt = clean_name("".join(pn.itertext()))
            if not is_clean_cjk(txt, 2, 8):
                continue
            if pn.attrib.get("type") == "alternative":
                alt_names.append(txt)
            else:
                main_names.append(txt)

        rich = bibls * 3 + (6 if has_concise else 0) + (2 if is_monk else 0) + min(len(alt_names), 10)
        if rich >= 2:
            w_main = compute_log_weight(rich, max_ref=180.0, floor=-0.55, ceil=1.45)
            for mn in main_names:
                add_term("person", mn, w_main)
                p_kept += 1
            # Keep curated alternatives (all 3+ char or notable 2-char dharma/posthumous names)
            if rich >= 6:
                w_alt = compute_log_weight(rich * 0.75, max_ref=180.0, floor=-0.65, ceil=1.20)
                for an in alt_names:
                    if len(an) >= 3 or rich >= 12:
                        add_term("person", an, w_alt)
                        alt_kept += 1
        elem.clear()
    print(f"   Person main terms={p_kept}, alt terms={alt_kept}, unique_chs={len(cat_chs['person'])}")

    # 2. Place Authority
    print("2/3 Parsing Buddhist_Studies_Place_Authority.xml...")
    place_xml = dila_root / "authority_place/Buddhist_Studies_Place_Authority.xml"
    pl_kept = 0
    for _, elem in ET.iterparse(place_xml, events=("end",)):
        if elem.tag != f"{TEI_NS}place":
            continue
        note_el = elem.find(f"{TEI_NS}note")
        note_len = len("".join(note_el.itertext()).strip()) if note_el is not None else 0
        has_geo = elem.find(f".//{TEI_NS}geo") is not None

        zh_names: list[str] = []
        for pn in elem.findall(f"{TEI_NS}placeName"):
            lang = pn.attrib.get(XML_LANG, "")
            if lang and not lang.startswith("zho"):
                continue
            txt = clean_name("".join(pn.itertext()))
            if is_clean_cjk(txt, 2, 8):
                zh_names.append(txt)

        for idx, nm in enumerate(zh_names):
            is_temple_or_site = nm.endswith(BUDDHIST_PLACE_SUFFIXES)
            # Keep all places with notes OR explicit temple/sacred-site suffixes
            if note_len == 0 and not is_temple_or_site:
                continue
            score = (15 if note_len > 30 else (6 if note_len > 0 else 2)) + (5 if is_temple_or_site else 0) + (2 if has_geo else 0)
            if idx > 0:
                score *= 0.7
            w = compute_log_weight(score, max_ref=40.0, floor=-0.60, ceil=1.15)
            add_term("place", nm, w)
            pl_kept += 1
        elem.clear()
    print(f"   Place terms processed={pl_kept}, unique_chs={len(cat_chs['place'])}")

    # 3. Tripitaka Catalog Authority (authority_catalog/json/*.json)
    print("3/3 Parsing authority_catalog/json/*.json (大藏经书目)...")
    cat_dir = dila_root / "authority_catalog/json"
    sutra_kept = 0
    for jf in sorted(cat_dir.glob("*.json")):
        canon_code = jf.stem  # e.g., T (大正藏), X (卍續藏), J (嘉興藏)
        data = json.loads(jf.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        canon_boost = 20 if canon_code == "T" else (8 if canon_code in ("X", "J", "A", "F", "K", "Q") else 3)
        for item in data.values():
            if not isinstance(item, dict):
                continue
            raw_title = (item.get("title") or "").strip()
            if not raw_title or BAD_CATALOG_RE.search(raw_title):
                continue
            cleaned = VOL_SUFFIX_RE.sub("", raw_title).strip()
            cleaned = clean_name(cleaned)
            juans = int(item.get("juans") or 1)
            chars = int(item.get("cjk_chars") or 0)
            score = canon_boost + min(juans, 60) * 1.5 + (5 if chars >= 10000 else 0)
            w = compute_log_weight(score, max_ref=120.0, floor=-0.50, ceil=1.35)

            if is_clean_cjk(cleaned, 2, 12):
                add_term("sutra", cleaned, w)
                sutra_kept += 1
                # Also add short title without leading "佛說" (e.g., 佛說阿彌陀經 -> 阿彌陀經)
                if cleaned.startswith("佛說") and len(cleaned) >= 5:
                    short_t = cleaned[2:]
                    if is_clean_cjk(short_t, 3, 10):
                        add_term("sutra", short_t, round(min(1.40, w + 0.05), 4))
                        sutra_kept += 1

    # Add a small high-frequency core set of universal Buddhist sutras/appellations if absent or boost them
    core_boosts = [
        ("person", "釋迦牟尼", 1.45),
        ("person", "阿彌陀佛", 1.45),
        ("person", "觀世音菩薩", 1.45),
        ("person", "文殊菩薩", 1.35),
        ("person", "普賢菩薩", 1.35),
        ("person", "地藏菩薩", 1.35),
        ("person", "彌勒菩薩", 1.35),
        ("person", "鳩摩羅什", 1.45),
        ("person", "玄奘", 1.45),
        ("person", "慧能", 1.40),
        ("person", "智顗", 1.35),
        ("person", "菩提達摩", 1.35),
        ("sutra", "金剛般若波羅蜜經", 1.40),
        ("sutra", "般若波羅蜜多心經", 1.45),
        ("sutra", "妙法蓮華經", 1.45),
        ("sutra", "大方廣佛華嚴經", 1.40),
        ("sutra", "地藏菩薩本願經", 1.40),
        ("sutra", "瑜伽師地論", 1.35),
        ("sutra", "大乘起信論", 1.35),
        ("sutra", "阿彌陀經", 1.40),
        ("sutra", "維摩詰所說經", 1.35),
        ("sutra", "楞嚴經", 1.40),
        ("sutra", "大般涅槃經", 1.35),
        ("sutra", "大智度論", 1.35),
        ("sutra", "成唯識論", 1.35),
        ("sutra", "摩訶止觀", 1.35),
        ("sutra", "六祖壇經", 1.40),
        ("sutra", "高僧傳", 1.35),
        ("sutra", "景德傳燈錄", 1.35),
        ("place", "祇樹給孤獨園", 1.25),
        ("place", "那爛陀寺", 1.30),
        ("place", "靈鷲山", 1.30),
    ]
    for cat, trad, w in core_boosts:
        add_term(cat, trad, w)

    print(f"   Sutra terms processed={sutra_kept}, unique_chs={len(cat_chs['sutra'])}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #01 DILA Buddhist multi-IME dictionaries")
    parser.add_argument("--dila-dir", required=True, help="Path to cloned DILA Authority-Databases repo")
    parser.add_argument("--out-dir", required=True, help="Output directory (e.g. dicts/01-dila-buddhist)")
    parser.add_argument("--version", default="2026.12.01", help="DILA release version")
    args = parser.parse_args()

    conv = SmartPinyinConverter(
        phrase_overrides=BUDDHIST_PHRASE_OVERRIDES,
        char_overrides_when_trad=BUDDHIST_CHAR_OVERRIDES,
    )
    cat_chs, cat_cht = extract_dila(Path(args.dila_dir), conv)

    print("\nExporting multi-IME formats...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="dila_buddhist",
        version=args.version,
        source_desc="DILA Buddhist Studies Authority Databases (CC BY-SA 3.0) https://github.com/DILA-edu/Authority-Databases",
    )
    print("\n=== BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
