#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #05: Traditional Chinese Medicine (中医药全库：药材·方剂·穴位·病证·经络) multi-IME dictionary.

Sources:
  - xiaogege6697/tcm-db (herbs, formulas, symptoms, syndromes, treatment methods, classics)
  - Elwyn921/Acu361 (WHO 361 standard acupuncture points & meridians)
  - Curated classical TCM core herbs, formulas & syndromes with TCM-specific polyphone fixes
    (e.g. 白术 bai'zhu, 膻中 dan'zhong, 肾俞 shen'shu, 阿胶 e'jiao, 桔梗 jie'geng, 攒竹 cuan'zhu).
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


TCM_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # 中药异读
    "白術": ["bai", "zhu"], "白术": ["bai", "zhu"],
    "蒼術": ["cang", "zhu"], "苍术": ["cang", "zhu"],
    "莪術": ["e", "zhu"], "莪术": ["e", "zhu"],
    "於術": ["yu", "zhu"], "于术": ["yu", "zhu"],
    "阿膠": ["e", "jiao"], "阿胶": ["e", "jiao"],
    "桔梗": ["jie", "geng"],
    "薄荷": ["bo", "he"],
    "枸杞": ["gou", "qi"],
    "茜草": ["qian", "cao"],
    "訶子": ["he", "zi"], "诃子": ["he", "zi"],
    "紫菀": ["zi", "wan"],
    "葶藶": ["ting", "li"], "葶苈": ["ting", "li"],
    "菟絲子": ["tu", "si", "zi"], "菟丝子": ["tu", "si", "zi"],
    "蒺藜": ["ji", "li"],
    "芫花": ["yuan", "hua"],
    "芫荽": ["yan", "sui"],
    "黃柏": ["huang", "bo"], "黄柏": ["huang", "bo"],
    "人參": ["ren", "shen"], "人参": ["ren", "shen"],
    "黨參": ["dang", "shen"], "党参": ["dang", "shen"],
    "丹參": ["dan", "shen"], "丹参": ["dan", "shen"],
    "沙參": ["sha", "shen"], "沙参": ["sha", "shen"],
    "苦參": ["ku", "shen"], "苦参": ["ku", "shen"],
    "玄參": ["xuan", "shen"], "玄参": ["xuan", "shen"],
    "太子參": ["tai", "zi", "shen"], "太子参": ["tai", "zi", "shen"],
    "西洋參": ["xi", "yang", "shen"], "西洋参": ["xi", "yang", "shen"],
    "拳參": ["quan", "shen"], "拳参": ["quan", "shen"],
    "紅參": ["hong", "shen"], "红参": ["hong", "shen"],
    "生曬參": ["sheng", "shai", "shen"], "生晒参": ["sheng", "shai", "shen"],
    "重樓": ["chong", "lou"], "重楼": ["chong", "lou"],
    "神麴": ["shen", "qu"], "神曲": ["shen", "qu"],
    "紅麴": ["hong", "qu"], "红曲": ["hong", "qu"],
    "六神麴": ["liu", "shen", "qu"], "六神曲": ["liu", "shen", "qu"],
    "川芎": ["chuan", "xiong"],
    "茯苓": ["fu", "ling"],
    "茯神": ["fu", "shen"],
    "豬苓": ["zhu", "ling"], "猪苓": ["zhu", "ling"],
    "澤瀉": ["ze", "xie"], "泽泻": ["ze", "xie"],
    "藿香": ["huo", "xiang"],
    "佩蘭": ["pei", "lan"], "佩兰": ["pei", "lan"],
    "柴胡": ["chai", "hu"],
    "黃芩": ["huang", "qin"], "黄芩": ["huang", "qin"],
    "黃連": ["huang", "lian"], "黄连": ["huang", "lian"],
    "黃芪": ["huang", "qi"], "黄芪": ["huang", "qi"],
    "炙甘草": ["zhi", "gan", "cao"],
    "附子": ["fu", "zi"],
    "乾薑": ["gan", "jiang"], "干姜": ["gan", "jiang"],
    "炮薑": ["pao", "jiang"], "炮姜": ["pao", "jiang"],
    "生薑": ["sheng", "jiang"], "生姜": ["sheng", "jiang"],
    "半夏": ["ban", "xia"],
    "法半夏": ["fa", "ban", "xia"],
    "清半夏": ["qing", "ban", "xia"],
    "薑半夏": ["jiang", "ban", "xia"], "姜半夏": ["jiang", "ban", "xia"],
    "天南星": ["tian", "nan", "xing"],
    "膽南星": ["dan", "nan", "xing"], "胆南星": ["dan", "nan", "xing"],
    "白芍": ["bai", "shao"],
    "赤芍": ["chi", "shao"],
    "熟地黃": ["shu", "di", "huang"], "熟地黄": ["shu", "di", "huang"],
    "生地黃": ["sheng", "di", "huang"], "生地黄": ["sheng", "di", "huang"],
    "山茱萸": ["shan", "zhu", "yu"],
    "吳茱萸": ["wu", "zhu", "yu"], "吴茱萸": ["wu", "zhu", "yu"],
    "連翹": ["lian", "qiao"], "连翘": ["lian", "qiao"],
    "辛夷": ["xin", "yi"],
    "藁本": ["gao", "ben"],
    "羌活": ["qiang", "huo"],
    "獨活": ["du", "huo"], "独活": ["du", "huo"],
    "威靈仙": ["wei", "ling", "xian"], "威灵仙": ["wei", "ling", "xian"],
    "秦艽": ["qin", "jiao"],
    "防己": ["fang", "ji"],
    "豨薟草": ["xi", "xian", "cao"], "豨莶草": ["xi", "xian", "cao"],
    "萆薢": ["bi", "xie"],
    "瞿麥": ["qu", "mai"], "瞿麦": ["qu", "mai"],
    "萹蓄": ["bian", "xu"],
    "海金沙": ["hai", "jin", "sha"],
    "茵陳": ["yin", "chen"], "茵陈": ["yin", "chen"],
    "蓽茇": ["bi", "ba"], "荜茇": ["bi", "ba"],
    "蓽澄茄": ["bi", "cheng", "qie"], "荜澄茄": ["bi", "cheng", "qie"],
    "枳實": ["zhi", "shi"], "枳实": ["zhi", "shi"],
    "枳殼": ["zhi", "qiao"], "枳壳": ["zhi", "qiao"],
    "佛手": ["fo", "shou"],
    "薤白": ["xie", "bai"],
    "萊菔子": ["lai", "fu", "zi"], "莱菔子": ["lai", "fu", "zi"],
    "鶴蝨": ["he", "shi"], "鹤虱": ["he", "shi"],
    "貫眾": ["guan", "zhong"], "贯众": ["guan", "zhong"],
    "白及": ["bai", "ji"],
    "仙鶴草": ["xian", "he", "cao"], "仙鹤草": ["xian", "he", "cao"],
    "蒲黃": ["pu", "huang"], "蒲黄": ["pu", "huang"],
    "延胡索": ["yan", "hu", "suo"],
    "鬱金": ["yu", "jin"], "郁金": ["yu", "jin"],
    "薑黃": ["jiang", "huang"], "姜黄": ["jiang", "huang"],
    "乳香": ["ru", "xiang"],
    "沒藥": ["mo", "yao"], "没药": ["mo", "yao"],
    "五靈脂": ["wu", "ling", "zhi"], "五灵脂": ["wu", "ling", "zhi"],
    "牛膝": ["niu", "xi"],
    "土鱉蟲": ["tu", "bie", "chong"], "土鳖虫": ["tu", "bie", "chong"],
    "水蛭": ["shui", "zhi"],
    "虻蟲": ["meng", "chong"], "虻虫": ["meng", "chong"],
    "旋覆花": ["xuan", "fu", "hua"],
    "瓜蔞": ["gua", "lou"], "瓜蒌": ["gua", "lou"],
    "貝母": ["bei", "mu"], "贝母": ["bei", "mu"],
    "川貝母": ["chuan", "bei", "mu"], "川贝母": ["chuan", "bei", "mu"],
    "浙貝母": ["zhe", "bei", "mu"], "浙贝母": ["zhe", "bei", "mu"],
    "竹茹": ["zhu", "ru"],
    "竹瀝": ["zhu", "li"], "竹沥": ["zhu", "li"],
    "天竺黃": ["tian", "zhu", "huang"], "天竺黄": ["tian", "zhu", "huang"],
    "款冬花": ["kuan", "dong", "hua"],
    "桑白皮": ["sang", "bai", "pi"],
    "枇杷葉": ["pi", "pa", "ye"], "枇杷叶": ["pi", "pa", "ye"],
    "朱砂": ["zhu", "sha"],
    "磁石": ["ci", "shi"],
    "龍骨": ["long", "gu"], "龙骨": ["long", "gu"],
    "琥珀": ["hu", "po"],
    "酸棗仁": ["suan", "zao", "ren"], "酸枣仁": ["suan", "zao", "ren"],
    "柏子仁": ["bai", "zi", "ren"],
    "遠志": ["yuan", "zhi"], "远志": ["yuan", "zhi"],
    "合歡皮": ["he", "huan", "pi"], "合欢皮": ["he", "huan", "pi"],
    "石決明": ["shi", "jue", "ming"], "石决明": ["shi", "jue", "ming"],
    "牡蠣": ["mu", "li"], "牡蛎": ["mu", "li"],
    "代赭石": ["dai", "zhe", "shi"],
    "羚羊角": ["ling", "yang", "jiao"],
    "鉤藤": ["gou", "teng"], "钩藤": ["gou", "teng"],
    "天麻": ["tian", "ma"],
    "地龍": ["di", "long"], "地龙": ["di", "long"],
    "全蠍": ["quan", "xie"], "全蝎": ["quan", "xie"],
    "蜈蚣": ["wu", "gong"],
    "僵蠶": ["jiang", "can"], "僵蚕": ["jiang", "can"],
    "麝香": ["she", "xiang"],
    "冰片": ["bing", "pian"],
    "蘇合香": ["su", "he", "xiang"], "苏合香": ["su", "he", "xiang"],
    "石菖蒲": ["shi", "chang", "pu"],
    "鹿茸": ["lu", "rong"],
    "巴戟天": ["ba", "ji", "tian"],
    "淫羊藿": ["yin", "yang", "huo"],
    "仙茅": ["xian", "mao"],
    "杜仲": ["du", "zhong"],
    "續斷": ["xu", "duan"], "续断": ["xu", "duan"],
    "肉蓯蓉": ["rou", "cong", "rong"], "肉苁蓉": ["rou", "cong", "rong"],
    "鎖陽": ["suo", "yang"], "锁阳": ["suo", "yang"],
    "補骨脂": ["bu", "gu", "zhi"], "补骨脂": ["bu", "gu", "zhi"],
    "益智仁": ["yi", "zhi", "ren"],
    "沙苑子": ["sha", "yuan", "zi"],
    "蛤蚧": ["ge", "jie"],
    "冬蟲夏草": ["dong", "chong", "xia", "cao"], "冬虫夏草": ["dong", "chong", "xia", "cao"],
    "當歸": ["dang", "gui"], "当归": ["dang", "gui"],
    "何首烏": ["he", "shou", "wu"], "何首乌": ["he", "shou", "wu"],
    "麥冬": ["mai", "dong"], "麦冬": ["mai", "dong"],
    "天冬": ["tian", "dong"],
    "玉竹": ["yu", "zhu"],
    "黃精": ["huang", "jing"], "黄精": ["huang", "jing"],
    "百合": ["bai", "he"],
    "女貞子": ["nv", "zhen", "zi"], "女贞子": ["nv", "zhen", "zi"],
    "墨旱蓮": ["mo", "han", "lian"], "墨旱莲": ["mo", "han", "lian"],
    "龜甲": ["gui", "jia"], "龟甲": ["gui", "jia"],
    "鱉甲": ["bie", "jia"], "鳖甲": ["bie", "jia"],
    "五味子": ["wu", "wei", "zi"],
    "烏梅": ["wu", "mei"], "乌梅": ["wu", "mei"],
    "五倍子": ["wu", "bei", "zi"],
    "罌粟殼": ["ying", "su", "qiao"], "罂粟壳": ["ying", "su", "qiao"],
    "肉豆蔻": ["rou", "dou", "kou"],
    "赤石脂": ["chi", "shi", "zhi"],
    "桑螵蛸": ["sang", "piao", "xiao"],
    "海螵蛸": ["hai", "piao", "xiao"],
    "金櫻子": ["jin", "ying", "zi"], "金樱子": ["jin", "ying", "zi"],
    "覆盆子": ["fu", "pen", "zi"],
    "蓮子": ["lian", "zi"], "莲子": ["lian", "zi"],
    "芡實": ["qian", "shi"], "芡实": ["qian", "shi"],
    "椿皮": ["chun", "pi"],
    "常山": ["chang", "shan"],
    "雄黃": ["xiong", "huang"], "雄黄": ["xiong", "huang"],
    "硫黃": ["liu", "huang"], "硫黄": ["liu", "huang"],
    "白礬": ["bai", "fan"], "白矾": ["bai", "fan"],
    "蛇床子": ["she", "chuang", "zi"],
    "蟾酥": ["chan", "su"],
    "斑蝥": ["ban", "mao"],
    "爐甘石": ["lu", "gan", "shi"], "炉甘石": ["lu", "gan", "shi"],
    "硼砂": ["peng", "sha"],
    # 针灸穴位异读
    "膻中": ["dan", "zhong"],
    "攢竹": ["cuan", "zhu"], "攒竹": ["cuan", "zhu"],
    "頰車": ["jia", "che"], "颊车": ["jia", "che"],
    "率谷": ["shuai", "gu"],
    "曲池": ["qu", "chi"],
    "曲澤": ["qu", "ze"], "曲泽": ["qu", "ze"],
    "曲骨": ["qu", "gu"],
    "曲泉": ["qu", "quan"],
    "曲鬢": ["qu", "bin"], "曲鬓": ["qu", "bin"],
    "曲垣": ["qu", "yuan"],
    "行間": ["xing", "jian"], "行间": ["xing", "jian"],
    "大敦": ["da", "dun"],
    "解溪": ["jie", "xi"],
    "強間": ["qiang", "jian"], "强间": ["qiang", "jian"],
    "長強": ["chang", "qiang"], "长强": ["chang", "qiang"],
    "沖陽": ["chong", "yang"], "冲阳": ["chong", "yang"],
    "奇經八脈": ["qi", "jing", "ba", "mai"], "奇经八脉": ["qi", "jing", "ba", "mai"],
    "重鎮安神": ["zhong", "zhen", "an", "shen"], "重镇安神": ["zhong", "zhen", "an", "shen"],
    "調和營衛": ["tiao", "he", "ying", "wei"], "调和营卫": ["tiao", "he", "ying", "wei"],
    "調經": ["tiao", "jing"], "调经": ["tiao", "jing"],
    "調氣": ["tiao", "qi"], "调气": ["tiao", "qi"],
    "少陰": ["shao", "yin"], "少阴": ["shao", "yin"],
    "少陽": ["shao", "yang"], "少阳": ["shao", "yang"],
    "厥陰": ["jue", "yin"], "厥阴": ["jue", "yin"],
    "太陰": ["tai", "yin"], "太阴": ["tai", "yin"],
    "太陽": ["tai", "yang"], "太阳": ["tai", "yang"],
    "陽明": ["yang", "ming"], "阳明": ["yang", "ming"],
    "中脘": ["zhong", "wan"],
    "上脘": ["shang", "wan"],
    "下脘": ["xia", "wan"],
    "足三里": ["zu", "san", "li"],
    "手三里": ["shou", "san", "li"],
    "三陰交": ["san", "yin", "jiao"], "三阴交": ["san", "yin", "jiao"],
    "陰陵泉": ["yin", "ling", "quan"], "阴陵泉": ["yin", "ling", "quan"],
    "陽陵泉": ["yang", "ling", "quan"], "阳陵泉": ["yang", "ling", "quan"],
    "委中": ["wei", "zhong"],
    "承山": ["cheng", "shan"],
    "崑崙": ["kun", "lun"], "昆仑": ["kun", "lun"],
    "湧泉": ["yong", "quan"], "涌泉": ["yong", "quan"],
    "合谷": ["he", "gu"],
    "百會": ["bai", "hui"], "百会": ["bai", "hui"],
    "印堂": ["yin", "tang"],
    "太衝": ["tai", "chong"], "太冲": ["tai", "chong"],
    "內關": ["nei", "guan"], "内关": ["nei", "guan"],
    "外關": ["wai", "guan"], "外关": ["wai", "guan"],
    "血海": ["xue", "hai"],
    "氣海": ["qi", "hai"], "气海": ["qi", "hai"],
    "關元": ["guan", "yuan"], "关元": ["guan", "yuan"],
    "天樞": ["tian", "shu"], "天枢": ["tian", "shu"],
    "大椎": ["da", "zhui"],
    "命門": ["ming", "men"], "命门": ["ming", "men"],
    "風池": ["feng", "chi"], "风池": ["feng", "chi"],
    "風府": ["feng", "fu"], "风府": ["feng", "fu"],
    "神門": ["shen", "men"], "神门": ["shen", "men"],
    "列缺": ["lie", "que"],
    "太淵": ["tai", "yuan"], "太渊": ["tai", "yuan"],
    "太溪": ["tai", "xi"],
    "照海": ["zhao", "hai"],
    "申脈": ["shen", "mai"], "申脉": ["shen", "mai"],
    "公孫": ["gong", "sun"], "公孙": ["gong", "sun"],
    "後溪": ["hou", "xi"], "后溪": ["hou", "xi"],
    "臨泣": ["lin", "qi"], "临泣": ["lin", "qi"],
    "足臨泣": ["zu", "lin", "qi"], "足临泣": ["zu", "lin", "qi"],
    "支溝": ["zhi", "gou"], "支沟": ["zhi", "gou"],
    "豐隆": ["feng", "long"], "丰隆": ["feng", "long"],
    "梁丘": ["liang", "qiu"],
    "犢鼻": ["du", "bi"], "犊鼻": ["du", "bi"],
    "環跳": ["huan", "tiao"], "环跳": ["huan", "tiao"],
    "肩井": ["jian", "jing"],
    "肩髃": ["jian", "yu"], "肩髃": ["jian", "yu"],
    "肩貞": ["jian", "zhen"], "肩贞": ["jian", "zhen"],
    "天宗": ["tian", "zong"],
    "聽宮": ["ting", "gong"], "听宫": ["ting", "gong"],
    "聽會": ["ting", "hui"], "听会": ["ting", "hui"],
    "翳風": ["yi", "feng"], "翳风": ["yi", "feng"],
    "迎香": ["ying", "xiang"],
    "地倉": ["di", "cang"], "地仓": ["di", "cang"],
    "四白": ["si", "bai"],
    "睛明": ["jing", "ming"],
    "瞳子髎": ["tong", "zi", "liao"],
    "絲竹空": ["si", "zhu", "kong"], "丝竹空": ["si", "zhu", "kong"],
    "魚際": ["yu", "ji"], "鱼际": ["yu", "ji"],
    "尺澤": ["chi", "ze"], "尺泽": ["chi", "ze"],
    "孔最": ["kong", "zui"],
    "勞宮": ["lao", "gong"], "劳宫": ["lao", "gong"],
    "中渚": ["zhong", "zhu"],
    "期門": ["qi", "men"], "期门": ["qi", "men"],
    "章門": ["zhang", "men"], "章门": ["zhang", "men"],
    "京門": ["jing", "men"], "京门": ["jing", "men"],
    "日月": ["ri", "yue"],
    "帶脈": ["dai", "mai"], "带脉": ["dai", "mai"],
    "大包": ["da", "bao"],
}

DUAL_READINGS: dict[str, list[str]] = {
    "阿胶": ["a'jiao"],
    "膻中": ["shan'zhong"],
    "黄柏": ["huang'bai"],
    "枳壳": ["zhi'ke"],
}

TRAILING_PAREN_RE = re.compile(r"\s*[（(\[【][^）)\]】]*[）)\]】]\s*$")
SPLIT_RE = re.compile(r"[、，,；;/／\s]+")


def post_fix_acupoint(trad: str, simp: str, syls: list[str], locked: list[bool]):
    # In acupuncture, Back-Shu / Shu-point suffix 俞 (e.g. 肾俞, 肺俞, 心俞, 肝俞, 脾俞, 胃俞, 膏肓俞) reads "shu"
    if simp.endswith("俞") and not locked[-1]:
        syls[-1] = "shu"
    # 穴 suffix
    if simp.endswith("俞穴") and len(syls) >= 2 and not locked[-2]:
        syls[-2] = "shu"


def extract_tcm(tcm_db_path: Path, acu_dir: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_term(cat: str, raw: str, weight: float, is_acu: bool = False):
        s = TRAILING_PAREN_RE.sub("", (raw or "").strip()).strip()
        if not is_clean_cjk(s, 2, 10):
            return
        simp = conv.to_simp(s)
        if not is_clean_cjk(simp, 2, 10):
            return
        trad = conv.to_trad(simp)
        if not is_clean_cjk(trad, 2, 10):
            return
        py = conv.to_pinyin(trad, simp, extra_post_fn=post_fix_acupoint if is_acu else None)
        if not py:
            return
        if weight > cat_chs[cat].get((simp, py), -999.0):
            cat_chs[cat][(simp, py)] = weight
        if weight > cat_cht[cat].get((trad, py), -999.0):
            cat_cht[cat][(trad, py)] = weight
        for alt_py in DUAL_READINGS.get(simp, []):
            w2 = round(weight - 0.15, 4)
            if w2 > cat_chs[cat].get((simp, alt_py), -999.0):
                cat_chs[cat][(simp, alt_py)] = w2
            if w2 > cat_cht[cat].get((trad, alt_py), -999.0):
                cat_cht[cat][(trad, alt_py)] = w2

    # 1. tcm_knowledge.db (herbs, formulas, acupoints, symptoms, syndromes, treatment_methods, books)
    print("1/3 Extracting from tcm_knowledge.db...")
    conn = sqlite3.connect(tcm_db_path)
    cur = conn.cursor()

    # Herbs + aliases (weighted by clinical case frequency)
    herb_freq = dict(cur.execute("SELECT herb_id, COUNT(*) FROM case_herbs GROUP BY herb_id").fetchall())
    for hid, name, alias in cur.execute("SELECT id, name, alias FROM herbs"):
        w = compute_log_weight(herb_freq.get(hid, 0) + 5, max_ref=120.0, floor=0.10, ceil=1.40)
        add_term("herb", name, w)
        if alias:
            for a in SPLIT_RE.split(alias):
                add_term("herb", a, round(w - 0.25, 4))

    # Formulas + aliases + folk_formulas
    form_freq = dict(cur.execute("SELECT formula_id, COUNT(*) FROM case_formulas GROUP BY formula_id").fetchall())
    for fid, name, alias in cur.execute("SELECT id, name, alias FROM formulas"):
        w = compute_log_weight(form_freq.get(fid, 0) + 5, max_ref=80.0, floor=0.10, ceil=1.40)
        add_term("formula", name, w)
        if alias:
            for a in SPLIT_RE.split(alias):
                add_term("formula", a, round(w - 0.25, 4))
    for (name,) in cur.execute("SELECT name FROM folk_formulas"):
        add_term("formula", name, 0.50)

    # Acupoints in tcm_knowledge.db
    for name, mer in cur.execute("SELECT name, meridian FROM acupoints"):
        add_term("acupoint", name, 1.15, is_acu=True)
        if name and is_clean_cjk(name, 2, 4) and not name.endswith("穴"):
            add_term("acupoint", name + "穴", 0.90, is_acu=True)
        if mer:
            add_term("meridian", mer, 1.00)

    # Symptoms, syndromes, treatment_methods, classical medical books
    for (name,) in cur.execute("SELECT name FROM symptoms"):
        add_term("syndrome", name, 0.45)
    for (name,) in cur.execute("SELECT name FROM syndromes"):
        add_term("syndrome", name, 0.85)
    for (name,) in cur.execute("SELECT name FROM treatment_methods"):
        add_term("method", name, 0.75)
    for (title,) in cur.execute("SELECT title FROM books"):
        add_term("classic", title, 1.10)
    for (bname,) in cur.execute("SELECT DISTINCT book_name FROM classics"):
        add_term("classic", bname, 1.15)
    conn.close()

    # 2. Acu361 (WHO 361 standard acupuncture points + 14 meridians)
    print("2/3 Extracting WHO 361 standard acupoints & meridians from Acu361...")
    pts_data = json.loads((acu_dir / "data/points.json").read_text(encoding="utf-8"))
    for pt in pts_data.get("points", []):
        zh = (pt.get("name_zh") or "").strip()
        if is_clean_cjk(zh, 2, 5):
            add_term("acupoint", zh, 1.10, is_acu=True)
            if not zh.endswith("穴"):
                add_term("acupoint", zh + "穴", 0.85, is_acu=True)

    mer_path = acu_dir / "data/meridians.json"
    if mer_path.exists():
        mdata = json.loads(mer_path.read_text(encoding="utf-8"))
        mlist = mdata.get("meridians", mdata) if isinstance(mdata, dict) else mdata
        if isinstance(mlist, list):
            for m in mlist:
                if isinstance(m, dict):
                    for k in ("name_zh", "full_name_zh", "short_name_zh", "name"):
                        v = m.get(k)
                        if isinstance(v, str) and is_clean_cjk(v.strip(), 2, 10):
                            add_term("meridian", v.strip(), 1.15)

    # 3. Core Pharmacopoeia herbs, classic formulas & TCM foundational terms
    print("3/3 Enriching with standard Chinese Pharmacopoeia herbs & classic TCM formulas...")
    core_herbs = [
        "人参", "党参", "西洋参", "太子参", "丹参", "玄参", "苦参", "北沙参", "南沙参", "黄芪", "白术", "苍术",
        "莪术", "茯苓", "茯神", "猪苓", "泽泻", "薏苡仁", "山药", "甘草", "炙甘草", "大枣", "当归", "熟地黄",
        "生地黄", "白芍", "赤芍", "阿胶", "何首乌", "川芎", "桂枝", "麻黄", "紫苏叶", "生姜", "干姜", "炮姜",
        "细辛", "荆芥", "防风", "羌活", "独活", "白芷", "藁本", "辛夷", "薄荷", "牛蒡子", "蝉蜕", "桑叶",
        "菊花", "葛根", "柴胡", "升麻", "蔓荆子", "石膏", "知母", "芦根", "天花粉", "栀子", "夏枯草", "决明子",
        "黄芩", "黄连", "黄柏", "龙胆草", "金银花", "连翘", "蒲公英", "紫花地丁", "鱼腥草", "败酱草", "板蓝根",
        "大青叶", "射干", "山豆根", "马勃", "白头翁", "穿心莲", "土茯苓", "重楼", "半枝莲", "白花蛇舌草", "牡丹皮",
        "水牛角", "紫草", "地骨皮", "青蒿", "银柴胡", "胡黄连", "大黄", "芒硝", "番泻叶", "火麻仁", "郁李仁",
        "芫花", "甘遂", "京大戟", "牵牛子", "巴豆", "威灵仙", "秦艽", "防己", "木瓜", "桑寄生", "五加皮", "豨莶草",
        "海风藤", "络石藤", "藿香", "佩兰", "厚朴", "砂仁", "白豆蔻", "草豆蔻", "草果", "车前子", "滑石", "木通",
        "通草", "瞿麦", "萹蓄", "萆薢", "海金沙", "金钱草", "茵陈", "虎杖", "附子", "肉桂", "吴茱萸", "小茴香",
        "丁香", "高良姜", "花椒", "胡椒", "荜茇", "陈皮", "青皮", "枳实", "枳壳", "木香", "沉香", "檀香", "川楝子",
        "乌药", "香附", "佛手", "薤白", "柿蒂", "山楂", "神曲", "麦芽", "谷芽", "莱菔子", "鸡内金", "使君子",
        "苦楝皮", "槟榔", "南瓜子", "鹤虱", "贯众", "小蓟", "大蓟", "地榆", "槐花", "侧柏叶", "白茅根", "三七",
        "茜草", "蒲黄", "白及", "仙鹤草", "艾叶", "炮姜", "延胡索", "郁金", "姜黄", "乳香", "没药", "五灵脂",
        "红花", "桃仁", "益母草", "泽兰", "牛膝", "川牛膝", "鸡血藤", "王不留行", "土鳖虫", "骨碎补", "马钱子",
        "自然铜", "水蛭", "虻虫", "三棱", "半夏", "法半夏", "清半夏", "姜半夏", "天南星", "胆南星", "禹白附",
        "白芥子", "皂荚", "旋覆花", "白前", "桔梗", "川贝母", "浙贝母", "瓜蒌", "竹茹", "竹沥", "天竺黄", "前胡",
        "海藻", "昆布", "苦杏仁", "紫苏子", "百部", "紫菀", "款冬花", "马兜铃", "枇杷叶", "桑白皮", "葶苈子",
        "白果", "胖大海", "朱砂", "磁石", "龙骨", "琥珀", "酸枣仁", "柏子仁", "远志", "合欢皮", "首乌藤", "石决明",
        "珍珠母", "牡蛎", "代赭石", "刺蒺藜", "罗布麻叶", "羚羊角", "牛黄", "钩藤", "天麻", "地龙", "全蝎", "蜈蚣",
        "僵蚕", "麝香", "冰片", "苏合香", "石菖蒲", "鹿茸", "巴戟天", "淫羊藿", "仙茅", "杜仲", "续断", "肉苁蓉",
        "锁阳", "补骨脂", "益智仁", "菟丝子", "沙苑子", "蛤蚧", "冬虫夏草", "核桃仁", "紫河车", "麦冬", "天冬",
        "玉竹", "黄精", "百合", "枸杞子", "墨旱莲", "女贞子", "龟甲", "鳖甲", "麻黄根", "浮小麦", "五味子", "乌梅",
        "五倍子", "罂粟壳", "诃子", "肉豆蔻", "赤石脂", "山茱萸", "覆盆子", "桑螵蛸", "金樱子", "海螵蛸", "莲子",
        "芡实", "椿皮", "雄黄", "硫黄", "白矾", "蛇床子", "蟾酥", "炉甘石", "硼砂",
    ]
    core_formulas = [
        "桂枝汤", "麻黄汤", "大青龙汤", "小青龙汤", "九味羌活汤", "银翘散", "桑菊饮", "麻杏石甘汤", "败毒散",
        "参苏饮", "大承气汤", "小承气汤", "调胃承气汤", "大黄牡丹汤", "温脾汤", "麻子仁丸", "济川煎", "十枣汤",
        "小柴胡汤", "大柴胡汤", "蒿芩清胆汤", "四逆散", "逍遥散", "加味逍遥散", "痛泻要方", "半夏泻心汤",
        "白虎汤", "竹叶石膏汤", "清营汤", "犀角地黄汤", "黄连解毒汤", "普济消毒饮", "仙方活命饮", "导赤散",
        "龙胆泻肝汤", "左金丸", "泻白散", "清胃散", "玉女煎", "葛根芩连汤", "芍药汤", "白头翁汤", "青蒿鳖甲汤",
        "清骨散", "当归六黄汤", "清暑益气汤", "六一散", "香薷散", "理中丸", "小建中汤", "大建中汤", "吴茱萸汤",
        "四逆汤", "当归四逆汤", "阳和汤", "四君子汤", "参苓白术散", "补中益气汤", "玉屏风散", "生脉散", "四物汤",
        "当归补血汤", "归脾汤", "八珍汤", "十全大补汤", "炙甘草汤", "六味地黄丸", "左归丸", "大补阴丸", "一贯煎",
        "百合固金汤", "肾气丸", "金匮肾气丸", "右归丸", "地黄饮子", "天王补心丹", "酸枣仁汤", "朱砂安神丸",
        "磁朱丸", "甘麦大枣汤", "安宫牛黄丸", "紫雪丹", "至宝丹", "苏合香丸", "牡蛎散", "真人养脏汤", "四神丸",
        "金锁固精丸", "桑螵蛸散", "固冲汤", "完带汤", "越鞠丸", "柴胡疏肝散", "瓜蒌薤白白酒汤", "半夏厚朴汤",
        "枳实薤白桂枝汤", "天台乌药散", "暖肝煎", "苏子降气汤", "定喘汤", "旋覆代赭汤", "橘皮竹茹汤", "桃核承气汤",
        "血府逐瘀汤", "复元活血汤", "补阳还五汤", "温经汤", "生化汤", "桂枝茯苓丸", "失笑散", "丹参饮", "十灰散",
        "四生丸", "咳血方", "小蓟饮子", "槐花散", "黄土汤", "川芎茶调散", "消风散", "牵正散", "玉真散", "羚角钩藤汤",
        "镇肝熄风汤", "天麻钩藤饮", "大定风珠", "杏苏散", "清燥救肺汤", "沙参麦冬汤", "麦门冬汤", "养阴清肺汤",
        "增液汤", "平胃散", "藿香正气散", "茵陈蒿汤", "八正散", "三仁汤", "甘露消毒丹", "连朴饮", "五苓散",
        "猪苓汤", "防己黄芪汤", "苓桂术甘汤", "真武汤", "实脾散", "萆薢分清饮", "羌活胜湿汤", "独活寄生汤",
        "二陈汤", "温胆汤", "茯苓丸", "清气化痰丸", "小陷胸汤", "贝母瓜蒌散", "苓甘五味姜辛汤", "半夏白术天麻汤",
        "保和丸", "枳实导滞丸", "木香槟榔丸", "健脾丸", "枳术丸", "乌梅丸", "肥儿丸",
    ]
    core_classics = [
        "黄帝内经", "素问", "灵枢", "难经", "伤寒论", "金匮要略", "神农本草经", "本草纲目",
        "备急千金要方", "千金翼方", "外台秘要", "太平惠民和剂局方", "脾胃论", "温病条辨", "温热论",
        "景岳全书", "医宗金鉴", "针灸甲乙经", "针灸大成", "脉经", "濒湖脉学", "汤头歌诀", "药性赋",
        "奇经八脉", "十二正经", "手太阴肺经", "手阳明大肠经", "足阳明胃经", "足太阴脾经",
        "手少阴心经", "手太阳小肠经", "足太阳膀胱经", "足少阴肾经", "手厥阴心包经", "手少阳三焦经",
        "足少阳胆经", "足厥阴肝经", "督脉", "任脉", "冲脉", "带脉", "阴维脉", "阳维脉", "阴跷脉", "阳跷脉",
    ]
    for h in core_herbs:
        add_term("herb", h, 1.35)
    for f in core_formulas:
        add_term("formula", f, 1.40)
    for c in core_classics:
        add_term("classic", c, 1.35)

    print(f"   Extracted herbs={len(cat_chs['herb'])}, formulas={len(cat_chs['formula'])}, acupoints={len(cat_chs['acupoint'])}, syndromes={len(cat_chs['syndrome'])}, classics={len(cat_chs['classic'])}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #05 TCM multi-IME dictionaries")
    parser.add_argument("--tcm-db", required=True, help="Path to tcm_knowledge.db")
    parser.add_argument("--acu-dir", required=True, help="Path to cloned Acu361 repo")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=TCM_PHRASE_OVERRIDES)
    cat_chs, cat_cht = extract_tcm(Path(args.tcm_db), Path(args.acu_dir), conv)

    print("Exporting multi-IME formats for #05 TCM...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="tcm_medicine",
        version=args.version,
        source_desc="xiaogege6697/tcm-db + Elwyn921/Acu361 (WHO 361 standard acupoints)",
    )
    print("\n=== #05 TCM BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
