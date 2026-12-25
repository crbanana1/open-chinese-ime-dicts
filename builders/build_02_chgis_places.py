#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #02: CHGIS / TGAZ China Historical Placenames multi-IME dictionary.

Source: Harvard University & Fudan University CHGIS v6 / TGAZ
        via https://github.com/kltng/tgaz-sqlite & https://chgis.hudci.org/
Covers: 82,000+ historical Chinese placenames (763 BCE to 1911 CE) with
        jurisdictional rank weighting, historical span weighting, and
        comprehensive ancient Chinese geographic polyphone correction.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


# Comprehensive Chinese historical & modern geographic polyphone overrides
CHINA_PLACE_POLYPHONES: dict[str, list[str]] = {
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "番禺": ["pan", "yu"],
    "番陽": ["po", "yang"], "番阳": ["po", "yang"],
    "鄱陽": ["po", "yang"], "鄱阳": ["po", "yang"],
    "六安": ["lu", "an"],
    "六合": ["lu", "he"],
    "歙縣": ["she", "xian"], "歙县": ["she", "xian"],
    "歙州": ["she", "zhou"],
    "單縣": ["shan", "xian"], "单县": ["shan", "xian"],
    "單州": ["shan", "zhou"], "单州": ["shan", "zhou"],
    "單父": ["shan", "fu"], "单父": ["shan", "fu"],
    "洪洞": ["hong", "tong"],
    "鉛山": ["yan", "shan"], "铅山": ["yan", "shan"],
    "監利": ["jian", "li"], "监利": ["jian", "li"],
    "臨朐": ["lin", "qu"], "临朐": ["lin", "qu"],
    "邛崍": ["qiong", "lai"], "邛崃": ["qiong", "lai"],
    "盱眙": ["xu", "yi"],
    "龜茲": ["qiu", "ci"], "龟兹": ["qiu", "ci"],
    "大宛": ["da", "yuan"],
    "吐蕃": ["tu", "bo"],
    "月氏": ["rou", "zhi"],
    "大月氏": ["da", "rou", "zhi"],
    "身毒": ["yuan", "du"],
    "尉犁": ["yu", "li"],
    "尉氏": ["wei", "shi"],
    "費縣": ["fei", "xian"], "费县": ["fei", "xian"],
    "解州": ["xie", "zhou"],
    "解縣": ["xie", "xian"], "解县": ["xie", "xian"],
    "解梁": ["xie", "liang"],
    "蔚州": ["yu", "zhou"],
    "蔚縣": ["yu", "xian"], "蔚县": ["yu", "xian"],
    "浚縣": ["xun", "xian"], "浚县": ["xun", "xian"],
    "濬縣": ["xun", "xian"],
    "浚儀": ["xun", "yi"], "浚仪": ["xun", "yi"],
    "繁峙": ["fan", "shi"],
    "泌陽": ["bi", "yang"], "泌阳": ["bi", "yang"],
    "亳州": ["bo", "zhou"],
    "亳縣": ["bo", "xian"], "亳县": ["bo", "xian"],
    "句容": ["ju", "rong"],
    "於潛": ["yu", "qian"], "于潜": ["yu", "qian"],
    "朝邑": ["zhao", "yi"],
    "朝歌": ["zhao", "ge"],
    "朝陽": ["chao", "yang"], "朝阳": ["chao", "yang"],
    "長安": ["chang", "an"], "长安": ["chang", "an"],
    "長沙": ["chang", "sha"], "长沙": ["chang", "sha"],
    "長樂": ["chang", "le"], "长乐": ["chang", "le"],
    "長治": ["chang", "zhi"], "长治": ["chang", "zhi"],
    "長平": ["chang", "ping"], "长平": ["chang", "ping"],
    "長興": ["chang", "xing"], "长兴": ["chang", "xing"],
    "樂清": ["yue", "qing"], "乐清": ["yue", "qing"],
    "樂平": ["le", "ping"], "乐平": ["le", "ping"],
    "樂安": ["le", "an"], "乐安": ["le", "an"],
    "樂亭": ["lao", "ting"], "乐亭": ["lao", "ting"],
    "樂陵": ["le", "ling"], "乐陵": ["le", "ling"],
    "華陰": ["hua", "yin"], "华阴": ["hua", "yin"],
    "華州": ["hua", "zhou"], "华州": ["hua", "zhou"],
    "華容": ["hua", "rong"], "华容": ["hua", "rong"],
    "無錫": ["wu", "xi"], "无锡": ["wu", "xi"],
    "重慶": ["chong", "qing"], "重庆": ["chong", "qing"],
    "重丘": ["chong", "qiu"],
    "阿克蘇": ["a", "ke", "su"], "阿克苏": ["a", "ke", "su"],
    "阿勒泰": ["a", "le", "tai"],
    "阿城": ["a", "cheng"],
    "阿壩": ["a", "ba"], "阿坝": ["a", "ba"],
    "阿拉善": ["a", "la", "shan"],
    "大城": ["dai", "cheng"],
    "柏鄉": ["bai", "xiang"], "柏乡": ["bai", "xiang"],
    "莘縣": ["shen", "xian"], "莘县": ["shen", "xian"],
    "莒縣": ["ju", "xian"], "莒县": ["ju", "xian"],
    "郯城": ["tan", "cheng"],
    "曲沃": ["qu", "wo"],
    "并州": ["bing", "zhou"], "幷州": ["bing", "zhou"],
    "宿遷": ["su", "qian"], "宿迁": ["su", "qian"],
    "宿州": ["su", "zhou"],
    "滎陽": ["xing", "yang"], "荥阳": ["xing", "yang"],
    "滎經": ["ying", "jing"], "荥经": ["ying", "jing"],
    "澠池": ["mian", "chi"], "渑池": ["mian", "chi"],
    "涪陵": ["fu", "ling"],
    "犍為": ["qian", "wei"], "犍为": ["qian", "wei"],
    "閬中": ["lang", "zhong"], "阆中": ["lang", "zhong"],
    "梓潼": ["zi", "tong"],
    "牂牁": ["zang", "ke"],
    "高句麗": ["gao", "gou", "li"], "高句丽": ["gao", "gou", "li"],
    "疏勒": ["shu", "le"],
    "于闐": ["yu", "tian"], "于阗": ["yu", "tian"],
    "焉耆": ["yan", "qi"],
    "突厥": ["tu", "jue"],
    "靺鞨": ["mo", "he"],
    "吐谷渾": ["tu", "yu", "hun"],
    "大興": ["da", "xing"], "大兴": ["da", "xing"],
    "興化": ["xing", "hua"], "兴化": ["xing", "hua"],
    "興安": ["xing", "an"], "兴安": ["xing", "an"],
    "嘉興": ["jia", "xing"], "嘉兴": ["jia", "xing"],
    "紹興": ["shao", "xing"], "绍兴": ["shao", "xing"],
    "中興": ["zhong", "xing"], "中兴": ["zhong", "xing"],
    "行唐": ["xing", "tang"],
    "行省": ["xing", "sheng"],
    "都勻": ["du", "yun"], "都匀": ["du", "yun"],
    "都昌": ["du", "chang"],
    "成都": ["cheng", "du"],
    "江都": ["jiang", "du"],
    "上都": ["shang", "du"],
    "大都": ["da", "du"],
    "中都": ["zhong", "du"],
    "東都": ["dong", "du"], "东都": ["dong", "du"],
    "西都": ["xi", "du"],
    "南都": ["nan", "du"],
    "陪都": ["pei", "du"],
    "豐都": ["feng", "du"], "丰都": ["feng", "du"],
    "宜都": ["yi", "du"],
    "寧都": ["ning", "du"], "宁都": ["ning", "du"],
    "于都": ["yu", "du"],
    "望都": ["wang", "du"],
    "益都": ["yi", "du"],
    "臨都": ["lin", "du"], "临都": ["lin", "du"],
    "鄄城": ["juan", "cheng"],
    "莘莊": ["xin", "zhuang"], "莘庄": ["xin", "zhuang"],
    "麗水": ["li", "shui"], "丽水": ["li", "shui"],
    "高麗": ["gao", "li"], "高丽": ["gao", "li"],
    "台州": ["tai", "zhou"], "臺州": ["tai", "zhou"],
    "天台": ["tian", "tai"], "天臺": ["tian", "tai"],
    "什邡": ["shi", "fang"],
    "藏南": ["zang", "nan"],
    "西藏": ["xi", "zang"],
    "衛藏": ["wei", "zang"], "卫藏": ["wei", "zang"],
    "前藏": ["qian", "zang"],
    "後藏": ["hou", "zang"], "后藏": ["hou", "zang"],
    "秘魯": ["bi", "lu"], "秘鲁": ["bi", "lu"],
    "蚌埠": ["beng", "bu"],
    "碭山": ["dang", "shan"], "砀山": ["dang", "shan"],
    "六盤山": ["liu", "pan", "shan"], "六盘山": ["liu", "pan", "shan"],
    "六盤水": ["liu", "pan", "shui"], "六盘水": ["liu", "pan", "shui"],
    "百色": ["bai", "se"],
    "石家莊": ["shi", "jia", "zhuang"], "石家庄": ["shi", "jia", "zhuang"],
    "廈門": ["xia", "men"], "厦门": ["xia", "men"],
    "歙": ["she"],  # handled via phrases above
    "牟平": ["mu", "ping"],
    "中牟": ["zhong", "mu"],
    "濟寧": ["ji", "ning"], "济宁": ["ji", "ning"],
    "濟南": ["ji", "nan"], "济南": ["ji", "nan"],
    "濟州": ["ji", "zhou"], "济州": ["ji", "zhou"],
    "濟源": ["ji", "yuan"], "济源": ["ji", "yuan"],
    "濟陽": ["ji", "yang"], "济阳": ["ji", "yang"],
    "齊齊哈爾": ["qi", "qi", "ha", "er"], "齐齐哈尔": ["qi", "qi", "ha", "er"],
    "烏魯木齊": ["wu", "lu", "mu", "qi"], "乌鲁木齐": ["wu", "lu", "mu", "qi"],
    "吐魯番": ["tu", "lu", "fan"], "吐鲁番": ["tu", "lu", "fan"],
    "庫車": ["ku", "che"], "库车": ["ku", "che"],
    "喀什": ["ka", "shi"],
    "葉爾羌": ["ye", "er", "qiang"], "叶尔羌": ["ye", "er", "qiang"],
    "伊犁": ["yi", "li"],
    "準噶爾": ["zhun", "ga", "er"], "准噶尔": ["zhun", "ga", "er"],
    "漠北": ["mo", "bei"],
    "漠南": ["mo", "nan"],
    "河西走廊": ["he", "xi", "zou", "lang"],
    "函谷關": ["han", "gu", "guan"], "函谷关": ["han", "gu", "guan"],
    "潼關": ["tong", "guan"], "潼关": ["tong", "guan"],
    "雁門關": ["yan", "men", "guan"], "雁门关": ["yan", "men", "guan"],
    "玉門關": ["yu", "men", "guan"], "玉门关": ["yu", "men", "guan"],
    "劍門關": ["jian", "men", "guan"], "剑门关": ["jian", "men", "guan"],
    "嘉峪關": ["jia", "yu", "guan"], "嘉峪关": ["jia", "yu", "guan"],
    "山海關": ["shan", "hai", "guan"], "山海关": ["shan", "hai", "guan"],
    "居庸關": ["ju", "yong", "guan"], "居庸关": ["ju", "yong", "guan"],
}
# Remove single-char placeholder if accidentally present
CHINA_PLACE_POLYPHONES.pop("歙", None)

ADMIN_TIER_BOOST = (
    "行省", "布政司", "都司", "道", "路", "府", "郡", "州", "國", "国", "軍", "军", "監", "监", "衛", "卫", "縣", "县", "關", "关", "鎮", "镇", "驛", "驿"
)
BAD_SUBSTRS = ("未詳", "未知", "某", "不詳", "待考", "無名", "缺失")
TRAILING_PAREN_RE = re.compile(r"\s*[（(\[【][^）)\]】]*[）)\]】]\s*$")


def extract_chgis(db_path: Path, conv: SmartPinyinConverter):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Count children (administrative importance) & continuity per placename_id
    print("1/2 Computing jurisdictional & historical richness from tgaz.db...")
    child_cnt: dict[int, int] = dict(cur.execute("SELECT parent_id, COUNT(*) FROM part_of GROUP BY parent_id").fetchall())
    prec_cnt: dict[int, int] = dict(cur.execute("SELECT placename_id, COUNT(*) FROM prec_by GROUP BY placename_id").fetchall())

    meta_map: dict[int, tuple[int, int, bool, str]] = {}
    for pid, data_src, beg_yr, end_yr, snote_id in cur.execute("""
        SELECT m.id, m.data_src, COALESCE(m.beg_yr, 0), COALESCE(m.end_yr, 0), p.snote_id
        FROM mv_pn_srch m
        LEFT JOIN placename p ON m.id = p.id
    """):
        span = 0
        if beg_yr and end_yr and beg_yr > -2000 and end_yr <= 2000 and end_yr >= beg_yr:
            span = min(end_yr - beg_yr, 1500)
        elif beg_yr and end_yr == 9999 and beg_yr > -2000:
            span = min(1911 - beg_yr, 1500)
        meta_map[pid] = (span, child_cnt.get(pid, 0) + prec_cnt.get(pid, 0) * 2, bool(snote_id), data_src or "")

    # Collect Chinese spellings (script_id 1=trad, 2=simp, 3=variant)
    print("2/2 Extracting Chinese historical placenames...")
    by_pid: dict[int, dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    for pid, sid, form in cur.execute("""
        SELECT placename_id, script_id, written_form
        FROM spelling
        WHERE script_id IN (1, 2, 3) AND written_form IS NOT NULL
    """):
        form = TRAILING_PAREN_RE.sub("", form.strip()).strip()
        if is_clean_cjk(form, 2, 8) and not any(b in form for b in BAD_SUBSTRS):
            by_pid[pid][sid].append(form)

    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_place(cat: str, trad: str, simp: str, weight: float):
        if not is_clean_cjk(simp, 2, 8) or not is_clean_cjk(trad, 2, 8):
            return
        py = conv.to_pinyin(trad, simp)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight

    agg_scores: dict[tuple[str, str, str], float] = {}

    for pid, scripts in by_pid.items():
        span, rels, has_note, data_src = meta_map.get(pid, (0, 0, False, ""))
        trads = scripts.get(1, [])
        simps = scripts.get(2, [])
        variants = scripts.get(3, [])

        # Pair primary trad + simp
        pairs: list[tuple[str, str, float]] = []
        if trads and simps:
            pairs.append((trads[0], simps[0], 1.0))
            for t in trads[1:]:
                pairs.append((t, conv.to_simp(t), 0.7))
        elif trads:
            for idx, t in enumerate(trads):
                pairs.append((t, conv.to_simp(t), 1.0 if idx == 0 else 0.7))
        elif simps:
            for idx, s in enumerate(simps):
                pairs.append((conv.to_trad(s), s, 1.0 if idx == 0 else 0.7))
        for v in variants:
            pairs.append((v, conv.to_simp(v), 0.6))

        base_score = 2.0 + rels * 3.0 + (span / 50.0) + (6.0 if has_note else 0.0) + (3.0 if data_src == "CHGIS" else 0.0)

        for trad, simp, mult in pairs:
            # Determine category (admin vs settlement/feature)
            if simp.endswith(("行省", "布政司", "道", "路", "府", "郡", "州", "国", "军", "监", "卫", "县", "省")):
                cat = "admin"
                tier_boost = 8.0 if simp.endswith(("行省", "府", "郡", "州", "道", "路", "国")) else 3.0
            else:
                cat = "settlement"
                tier_boost = 2.0 if simp.endswith(("关", "镇", "驿", "城", "山", "河", "江", "湖", "海", "岛", "寨", "堡", "营")) else 0.0

            sc = (base_score + tier_boost) * mult
            key = (cat, trad, simp)
            agg_scores[key] = agg_scores.get(key, 0.0) + sc

            # Also add bare historical stem for famous 3-char 郡/州/府/县/国 names if >=2 chars
            if len(simp) >= 3 and simp[-1] in ("郡", "府", "县", "国") and len(trad) == len(simp):
                stem_s = simp[:-1]
                stem_t = trad[:-1]
                if len(stem_s) >= 2:
                    skey = (cat, stem_t, stem_s)
                    agg_scores[skey] = agg_scores.get(skey, 0.0) + sc * 0.65

    for (cat, trad, simp), total_sc in agg_scores.items():
        w = compute_log_weight(total_sc, max_ref=1200.0, floor=-0.65, ceil=1.40)
        add_place(cat, trad, simp, w)

    # Ensure famous historical landmarks/passes/ancient capitals have strong clean weights
    famous_landmarks = [
        ("admin", "長安", "长安", 1.45),
        ("admin", "洛陽", "洛阳", 1.45),
        ("admin", "咸陽", "咸阳", 1.40),
        ("admin", "汴京", "汴京", 1.35),
        ("admin", "臨安", "临安", 1.40),
        ("admin", "金陵", "金陵", 1.40),
        ("admin", "應天府", "应天府", 1.35),
        ("admin", "順天府", "顺天府", 1.35),
        ("admin", "會稽郡", "会稽郡", 1.35),
        ("admin", "河西走廊", "河西走廊", 1.35),
        ("settlement", "函谷關", "函谷关", 1.35),
        ("settlement", "潼關", "潼关", 1.35),
        ("settlement", "雁門關", "雁门关", 1.35),
        ("settlement", "玉門關", "玉门关", 1.35),
        ("settlement", "劍門關", "剑门关", 1.30),
        ("settlement", "山海關", "山海关", 1.35),
        ("settlement", "嘉峪關", "嘉峪关", 1.35),
        ("settlement", "居庸關", "居庸关", 1.30),
        ("settlement", "五丈原", "五丈原", 1.30),
        ("settlement", "垓下", "垓下", 1.25),
        ("settlement", "赤壁", "赤壁", 1.35),
    ]
    for cat, t, s, w in famous_landmarks:
        add_place(cat, t, s, w)

    conn.close()
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #02 CHGIS/TGAZ historical placenames dictionaries")
    parser.add_argument("--db", required=True, help="Path to tgaz.db")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.03.25", help="TGAZ snapshot version")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=CHINA_PLACE_POLYPHONES)
    cat_chs, cat_cht = extract_chgis(Path(args.db), conv)

    print("Exporting multi-IME formats for #02 CHGIS...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="chgis_places",
        version=args.version,
        source_desc="CHGIS v6 / TGAZ (Harvard & Fudan Universities) via kltng/tgaz-sqlite",
    )
    print("\n=== #02 CHGIS BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
