#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #03: Chinese Classical Poetry, Cipai/Qupai, Titles & Famous Verses multi-IME dictionary.

Source: https://github.com/chinese-poetry/chinese-poetry (MIT License)
Extracts:
  - Cipai (词牌名) & Qupai (曲牌名) across Song Ci, Five Dynasties, Nalan, and Yuan Qu
  - Classical anthology titles & poets (唐诗三百首, 宋词三百首, 诗经, 楚辞, 元曲, 曹操诗集, 纳兰性德, 蒙学, 四书五经)
  - Curated famous 4/5/7-character poetry verses (prioritizing classic anthologies & major poets)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


POETRY_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # 词牌 / 曲牌 / 乐府异读
    "水調歌頭": ["shui", "diao", "ge", "tou"], "水调歌头": ["shui", "diao", "ge", "tou"],
    "清平調": ["qing", "ping", "diao"], "清平调": ["qing", "ping", "diao"],
    "調笑令": ["diao", "xiao", "ling"], "调笑令": ["diao", "xiao", "ling"],
    "清平樂": ["qing", "ping", "yue"], "清平乐": ["qing", "ping", "yue"],
    "永遇樂": ["yong", "yu", "le"], "永遇乐": ["yong", "yu", "le"],
    "行香子": ["xing", "xiang", "zi"],
    "長相思": ["chang", "xiang", "si"], "长相思": ["chang", "xiang", "si"],
    "長恨歌": ["chang", "hen", "ge"], "长恨歌": ["chang", "hen", "ge"],
    "行路難": ["xing", "lu", "nan"], "行路难": ["xing", "lu", "nan"],
    "琵琶行": ["pi", "pa", "xing"],
    "兵車行": ["bing", "che", "xing"], "兵车行": ["bing", "che", "xing"],
    "麗人行": ["li", "ren", "xing"], "丽人行": ["li", "ren", "xing"],
    "短歌行": ["duan", "ge", "xing"],
    "燕歌行": ["yan", "ge", "xing"],
    "將進酒": ["qiang", "jin", "jiu"], "将进酒": ["qiang", "jin", "jiu"],
    "樂府": ["yue", "fu"], "乐府": ["yue", "fu"],
    "單于": ["chan", "yu"], "单于": ["chan", "yu"],
    "天姥": ["tian", "mu"],
    "扁舟": ["pian", "zhou"],
    "參差": ["cen", "ci"], "参差": ["cen", "ci"],
    "窈窕": ["yao", "tiao"],
    "雎鳩": ["ju", "jiu"], "雎鸠": ["ju", "jiu"],
    "蒹葭": ["jian", "jia"],
    "重陽": ["chong", "yang"], "重阳": ["chong", "yang"],
    "重門": ["chong", "men"], "重门": ["chong", "men"],
    "萬重山": ["wan", "chong", "shan"], "万重山": ["wan", "chong", "shan"],
    "朝辭": ["zhao", "ci"], "朝辞": ["zhao", "ci"],
    "朝如": ["zhao", "ru"],
    "朝來": ["zhao", "lai"], "朝来": ["zhao", "lai"],
    "朝暮": ["zhao", "mu"],
    "朝露": ["zhao", "lu"],
    "朝雲": ["zhao", "yun"], "朝云": ["zhao", "yun"],
    "今朝": ["jin", "zhao"],
    "明朝": ["ming", "zhao"],
    "一朝": ["yi", "zhao"],
    "花朝": ["hua", "zhao"],
    "長安": ["chang", "an"], "长安": ["chang", "an"],
    "長沙": ["chang", "sha"], "长沙": ["chang", "sha"],
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "曲江": ["qu", "jiang"],
    "采薇": ["cai", "wei"],
    "鹿鳴": ["lu", "ming"], "鹿鸣": ["lu", "ming"],
    "離騷": ["li", "sao"], "离骚": ["li", "sao"],
    "山鬼": ["shan", "gui"],
    "國殤": ["guo", "shang"], "国殇": ["guo", "shang"],
    "龜茲": ["qiu", "ci"], "龟兹": ["qiu", "ci"],
    "吐蕃": ["tu", "bo"],
    "吐谷渾": ["tu", "yu", "hun"],
    "可汗": ["ke", "han"],
    "燕山": ["yan", "shan"],
    "燕然": ["yan", "ran"],
    "折桂令": ["zhe", "gui", "ling"],
    "天淨沙": ["tian", "jing", "sha"], "天净沙": ["tian", "jing", "sha"],
    "山坡羊": ["shan", "po", "yang"],
    "朝天子": ["chao", "tian", "zi"],
    "點絳唇": ["dian", "jiang", "chun"], "点绛唇": ["dian", "jiang", "chun"],
    "聲聲慢": ["sheng", "sheng", "man"], "声声慢": ["sheng", "sheng", "man"],
    "青玉案": ["qing", "yu", "an"],
    "念奴嬌": ["nian", "nu", "jiao"], "念奴娇": ["nian", "nu", "jiao"],
    "滿江紅": ["man", "jiang", "hong"], "满江红": ["man", "jiang", "hong"],
    "沁園春": ["qin", "yuan", "chun"], "沁园春": ["qin", "yuan", "chun"],
    "鷓鴣天": ["zhe", "gu", "tian"], "鹧鸪天": ["zhe", "gu", "tian"],
    "臨江仙": ["lin", "jiang", "xian"], "临江仙": ["lin", "jiang", "xian"],
    "西江月": ["xi", "jiang", "yue"],
    "卜算子": ["bu", "suan", "zi"],
    "漁家傲": ["yu", "jia", "ao"], "渔家傲": ["yu", "jia", "ao"],
    "蘇幕遮": ["su", "mu", "zhe"], "苏幕遮": ["su", "mu", "zhe"],
    "破陣子": ["po", "zhen", "zi"], "破阵子": ["po", "zhen", "zi"],
    "賀新郎": ["he", "xin", "lang"], "贺新郎": ["he", "xin", "lang"],
    "摸魚兒": ["mo", "yu", "er"], "摸鱼儿": ["mo", "yu", "er"],
    "八聲甘州": ["ba", "sheng", "gan", "zhou"], "八声甘州": ["ba", "sheng", "gan", "zhou"],
    "雨霖鈴": ["yu", "lin", "ling"], "雨霖铃": ["yu", "lin", "ling"],
    "揚州慢": ["yang", "zhou", "man"], "扬州慢": ["yang", "zhou", "man"],
    "鵲橋仙": ["que", "qiao", "xian"], "鹊桥仙": ["que", "qiao", "xian"],
    "釵頭鳳": ["chai", "tou", "feng"], "钗头凤": ["chai", "tou", "feng"],
    "驀山溪": ["mo", "shan", "xi"], "蓦山溪": ["mo", "shan", "xi"],
    "菩薩蠻": ["pu", "sa", "man"], "菩萨蛮": ["pu", "sa", "man"],
    "減字木蘭花": ["jian", "zi", "mu", "lan", "hua"], "减字木兰花": ["jian", "zi", "mu", "lan", "hua"],
    "浣溪沙": ["huan", "xi", "sha"],
    "采桑子": ["cai", "sang", "zi"],
    "踏莎行": ["ta", "suo", "xing"],
    "洞仙歌": ["dong", "xian", "ge"],
    "滿庭芳": ["man", "ting", "fang"], "满庭芳": ["man", "ting", "fang"],
    "江城子": ["jiang", "cheng", "zi"],
    "如夢令": ["ru", "meng", "ling"], "如梦令": ["ru", "meng", "ling"],
    "蝶戀花": ["die", "lian", "hua"], "蝶恋花": ["die", "lian", "hua"],
    "浪淘沙": ["lang", "tao", "sha"],
    "虞美人": ["yu", "mei", "ren"],
    "憶江南": ["yi", "jiang", "nan"], "忆江南": ["yi", "jiang", "nan"],
    "憶秦娥": ["yi", "qin", "e"], "忆秦娥": ["yi", "qin", "e"],
    "定風波": ["ding", "feng", "bo"], "定风波": ["ding", "feng", "bo"],
    "望海潮": ["wang", "hai", "chao"],
    "醉花陰": ["zui", "hua", "yin"], "醉花阴": ["zui", "hua", "yin"],
    "一剪梅": ["yi", "jian", "mei"],
    "南鄉子": ["nan", "xiang", "zi"], "南乡子": ["nan", "xiang", "zi"],
    "醜奴兒": ["chou", "nu", "er"], "丑奴儿": ["chou", "nu", "er"],
    "生查子": ["sheng", "zha", "zi"],
    "相見歡": ["xiang", "jian", "huan"], "相见欢": ["xiang", "jian", "huan"],
    "烏夜啼": ["wu", "ye", "ti"], "乌夜啼": ["wu", "ye", "ti"],
    "玉樓春": ["yu", "lou", "chun"], "玉楼春": ["yu", "lou", "chun"],
    "木蘭花": ["mu", "lan", "hua"], "木兰花": ["mu", "lan", "hua"],
    "鳳棲梧": ["feng", "qi", "wu"], "凤栖梧": ["feng", "qi", "wu"],
    "青門引": ["qing", "men", "yin"], "青门引": ["qing", "men", "yin"],
    "桂枝香": ["gui", "zhi", "xiang"],
    "六州歌頭": ["liu", "zhou", "ge", "tou"], "六州歌头": ["liu", "zhou", "ge", "tou"],
    "金縷曲": ["jin", "lv", "qu"], "金缕曲": ["jin", "lv", "qu"],
    "太常引": ["tai", "chang", "yin"],
    "南歌子": ["nan", "ge", "zi"],
    "訴衷情": ["su", "zhong", "qing"], "诉衷情": ["su", "zhong", "qing"],
    "好事近": ["hao", "shi", "jin"],
    "眼兒媚": ["yan", "er", "mei"], "眼儿媚": ["yan", "er", "mei"],
    "少年遊": ["shao", "nian", "you"], "少年游": ["shao", "nian", "you"],
    "天仙子": ["tian", "xian", "zi"],
    "千秋歲": ["qian", "qiu", "sui"], "千秋岁": ["qian", "qiu", "sui"],
    "阮郎歸": ["ruan", "lang", "gui"], "阮郎归": ["ruan", "lang", "gui"],
    "畫堂春": ["hua", "tang", "chun"], "画堂春": ["hua", "tang", "chun"],
    "清商怨": ["qing", "shang", "yuan"],
    "醉太平": ["zui", "tai", "ping"],
    "賣花聲": ["mai", "hua", "sheng"], "卖花声": ["mai", "hua", "sheng"],
}

DUAL_READINGS: dict[str, list[str]] = {
    "将进酒": ["jiang'jin'jiu"],
    "踏莎行": ["ta'sha'xing"],
    "扁舟": ["bian'zhou"],
    "生查子": ["sheng'cha'zi"],
}

TOP_POETS = {
    "李白", "杜甫", "白居易", "王维", "王維", "孟浩然", "李商隐", "李商隱", "杜牧", "刘禹锡", "劉禹錫",
    "韩愈", "韓愈", "柳宗元", "王昌龄", "王昌齡", "岑参", "岑參", "高适", "高適", "王之涣", "王之渙",
    "王勃", "陈子昂", "陳子昂", "张若虚", "張若虛", "李贺", "李賀", "韦应物", "韋應物", "贾岛", "賈島",
    "孟郊", "元稹", "刘长卿", "劉長卿", "张继", "張繼", "张籍", "張籍", "温庭筠", "溫庭筠", "韦庄", "韋莊",
    "李煜", "冯延巳", "馮延巳", "苏轼", "蘇軾", "辛弃疾", "辛棄疾", "李清照", "陆游", "陸游", "柳永",
    "欧阳修", "歐陽修", "王安石", "晏殊", "晏几道", "晏幾道", "秦观", "秦觀", "周邦彦", "周邦彥",
    "姜夔", "吴文英", "吳文英", "黄庭坚", "黃庭堅", "范仲淹", "范成大", "杨万里", "楊萬里", "岳飞", "岳飛",
    "文天祥", "贺铸", "賀鑄", "张先", "張先", "陈亮", "陳亮", "刘克庄", "劉克莊", "朱熹", "林逋",
    "纳兰性德", "納蘭性德", "关汉卿", "關漢卿", "马致远", "馬致遠", "白朴", "白樸", "郑光祖", "鄭光祖",
    "张养浩", "張養浩", "睢景臣", "乔吉", "喬吉", "张可久", "張可久", "曹操", "曹植", "陶渊明", "陶淵明",
    "屈原", "宋玉", "谢灵运", "謝靈運", "鲍照", "鮑照", "龚自珍", "龔自珍", "元好问", "元好問",
}

CLAUSE_SPLIT_RE = re.compile(r"[，。？！；：、,.?!;:\s「」『』《》〈〉（）()\[\]【】·・]+")


def clean_title(t: str) -> str:
    t = t.strip()
    t = re.sub(r"[（(\[【][^）)\]】]*[）)\]】]", "", t).strip()
    return t


def extract_poetry(cp_root: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_term(cat: str, raw: str, weight: float, is_trad_source: bool = False):
        raw = raw.strip()
        if not is_clean_cjk(raw, 2, 10):
            return
        if is_trad_source:
            trad = raw
            simp = conv.to_simp(trad)
        else:
            simp = conv.to_simp(raw)
            trad = conv.to_trad(simp)
        if not is_clean_cjk(simp, 2, 10) or not is_clean_cjk(trad, 2, 10):
            return
        py = conv.to_pinyin(trad, simp)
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

    cipai_cnt: Counter[str] = Counter()
    title_scores: dict[str, float] = {}
    verse_scores: dict[str, float] = {}

    def record_verses(paras: list[str], boost: float, allow_4_8: bool = True):
        for p in paras:
            for seg in CLAUSE_SPLIT_RE.split(p):
                seg = seg.strip()
                if not seg:
                    continue
                if allow_4_8 and len(seg) in (4, 5, 6, 7, 8) and is_clean_cjk(seg, 4, 8):
                    verse_scores[seg] = max(verse_scores.get(seg, 0.0), boost) + 0.5

    # 1. Core classic anthologies (highest priority!)
    print("1/4 Extracting curated anthologies (唐诗三百首, 宋词三百首, 诗经, 楚辞, 水墨唐诗, 曹操, 纳兰, 蒙学, 四书五经)...")
    anthology_files = [
        (cp_root / "全唐诗/唐诗三百首.json", 40.0, False),
        (cp_root / "宋词/宋词三百首.json", 40.0, False),
        (cp_root / "水墨唐诗/shuimotangshi.json", 30.0, False),
        (cp_root / "诗经/shijing.json", 35.0, False),
        (cp_root / "楚辞/chuci.json", 35.0, False),
        (cp_root / "曹操诗集/caocao.json", 30.0, False),
        (cp_root / "纳兰性德/纳兰性德诗集.json", 22.0, False),
        (cp_root / "论语/lunyu.json", 30.0, False),
    ]
    for path, boost, is_trad in anthology_files:
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict):
                continue
            rhy = clean_title(item.get("rhythmic") or "")
            if is_clean_cjk(rhy, 2, 7):
                cipai_cnt[rhy] += 20
            ttl = clean_title(item.get("title") or "")
            if "·" in ttl:
                parts = [clean_title(x) for x in ttl.split("·") if clean_title(x)]
                if parts and is_clean_cjk(parts[0], 2, 7):
                    cipai_cnt[parts[0]] += 10
                for pt in parts:
                    if is_clean_cjk(pt, 2, 8):
                        title_scores[pt] = max(title_scores.get(pt, 0.0), boost)
            elif is_clean_cjk(ttl, 2, 10):
                title_scores[ttl] = max(title_scores.get(ttl, 0.0), boost)
            paras = item.get("paragraphs") or item.get("content") or item.get("para") or []
            if isinstance(paras, list):
                record_verses(paras, boost)

    # Mengxue (三字经, 千字文, 声律启蒙, 弟子规, 百家姓, 增广贤文, 幼学琼林, 朱子家训)
    mx_dir = cp_root / "蒙学"
    if mx_dir.exists():
        for jf in sorted(mx_dir.glob("*.json")):
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
            except Exception:
                continue
            items = data if isinstance(data, list) else [data]
            for obj in items:
                if not isinstance(obj, dict):
                    continue
                if isinstance(obj.get("title"), str):
                    t = clean_title(obj["title"])
                    if is_clean_cjk(t, 2, 8):
                        title_scores[t] = max(title_scores.get(t, 0.0), 35.0)
                for key in ("paragraphs", "content"):
                    val = obj.get(key)
                    if isinstance(val, list):
                        for elem in val:
                            if isinstance(elem, str):
                                record_verses([elem], 20.0)
                            elif isinstance(elem, dict) and isinstance(elem.get("paragraphs"), list):
                                record_verses(elem["paragraphs"], 20.0)

    # 2. Five Dynasties (花间集, 南唐二主词) & Song Ci (all cipai + top poets' famous ci titles)
    print("2/4 Extracting Song Ci & Five Dynasties cipai and classic verses...")
    for jf in list((cp_root / "宋词").glob("ci.song.*.json")) + list((cp_root / "五代诗词").rglob("*.json")):
        if "preface" in jf.name or "author" in jf.name:
            continue
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, list):
            continue
        is_five_dyn = "五代诗词" in str(jf)
        for item in data:
            if not isinstance(item, dict):
                continue
            rhy = clean_title(item.get("rhythmic") or "")
            if is_clean_cjk(rhy, 2, 7):
                cipai_cnt[rhy] += 1
            if is_five_dyn:
                paras = item.get("paragraphs") or []
                if isinstance(paras, list):
                    record_verses(paras, 16.0)

    # 3. Yuan Qu (曲牌名 + top playwrights' titles)
    print("3/4 Extracting Yuan Qu qupai & classic titles...")
    yq_path = cp_root / "元曲/yuanqu.json"
    if yq_path.exists():
        for item in json.loads(yq_path.read_text(encoding="utf-8")):
            if not isinstance(item, dict):
                continue
            ttl = (item.get("title") or "").strip()
            for seg in re.split(r"[・·/／\s]+", ttl):
                seg = clean_title(seg)
                if is_clean_cjk(seg, 2, 6):
                    cipai_cnt[seg] += 2

    # 4. Tang Poems of major Tang poets (famous poem titles only, keeping dictionary crisp)
    print("4/4 Extracting major Tang poets' poem titles...")
    tang_dir = cp_root / "全唐诗"
    for jf in sorted(tang_dir.glob("poet.tang.*.json")):
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict):
                continue
            author = (item.get("author") or "").strip()
            if author not in TOP_POETS:
                continue
            ttl = clean_title(item.get("title") or "")
            ttl = re.sub(r"[並并]序$", "", ttl).strip()
            if is_clean_cjk(ttl, 2, 8):
                title_scores[ttl] = max(title_scores.get(ttl, 0.0), 14.0)

    # Ensure iconic classical titles & verses are always included with top weight
    iconic_titles = [
        "静夜思", "春晓", "登鹳雀楼", "将进酒", "蜀道难", "行路难", "琵琶行", "长恨歌", "梦游天姥吟留别",
        "望岳", "春望", "茅屋为秋风所破歌", "登高", "出师表", "岳阳楼记", "醉翁亭记", "滕王阁序",
        "赤壁赋", "前赤壁赋", "后赤壁赋", "兰亭集序", "桃花源记", "归去来兮辞", "阿房宫赋", "师说",
        "陋室铭", "爱莲说", "捕蛇者说", "小石潭记", "琵琶行", "燕歌行", "兵车行", "丽人行", "短歌行",
    ]
    for it in iconic_titles:
        title_scores[it] = max(title_scores.get(it, 0.0), 45.0)

    iconic_verses = [
        "床前明月光", "疑是地上霜", "举头望明月", "低头思故乡", "春眠不觉晓", "处处闻啼鸟",
        "白日依山尽", "黄河入海流", "欲穷千里目", "更上一层楼", "海内存知己", "天涯若比邻",
        "落霞与孤鹜齐飞", "秋水共长天一色", "明月几时有", "把酒问青天", "但愿人长久", "千里共婵娟",
        "大江东去", "浪淘尽", "人生若只如初见", "采菊东篱下", "悠然见南山", "路漫漫其修远兮",
        "吾将上下而求索", "会当凌绝顶", "一览众山小", "天生我材必有用", "千金散尽还复来",
        "长风破浪会有时", "直挂云帆济沧海", "先天下之忧而忧", "后天下之乐而乐",
    ]
    for iv in iconic_verses:
        verse_scores[iv] = max(verse_scores.get(iv, 0.0), 48.0)

    # Convert cipai/qupai (only those appearing >= 2 times to filter noise)
    for cp_name, cnt in cipai_cnt.items():
        if cnt >= 2:
            w = compute_log_weight(cnt * 4.0, max_ref=1000.0, floor=-0.30, ceil=1.40)
            add_term("cipai", cp_name, w, is_trad_source=False)

    # Convert titles
    for ttl, sc in title_scores.items():
        ttl = re.sub(r"[並并]序$", "", ttl).strip()
        if is_clean_cjk(ttl, 2, 10):
            w = compute_log_weight(sc, max_ref=50.0, floor=-0.45, ceil=1.35)
            add_term("title", ttl, w, is_trad_source=False)

    # Convert curated anthology verses
    for vs, sc in verse_scores.items():
        if sc >= 15.0:
            w = compute_log_weight(sc, max_ref=50.0, floor=-0.50, ceil=1.35)
            add_term("verse", vs, w, is_trad_source=False)

    # Add poets
    for p in TOP_POETS:
        add_term("poet", p, 1.35, is_trad_source=False)

    print(f"   Extracted cipai={len(cat_chs['cipai'])}, titles={len(cat_chs['title'])}, verses={len(cat_chs['verse'])}, poets={len(cat_chs['poet'])}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #03 Chinese Classical Poetry multi-IME dictionaries")
    parser.add_argument("--poetry-dir", required=True, help="Path to cloned chinese-poetry repo")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.25", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=POETRY_PHRASE_OVERRIDES)
    cat_chs, cat_cht = extract_poetry(Path(args.poetry_dir), conv)

    print("Exporting multi-IME formats for #03 Chinese Poetry...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=Path(args.out_dir),
        prefix="chinese_poetry",
        version=args.version,
        source_desc="chinese-poetry (MIT License) https://github.com/chinese-poetry/chinese-poetry",
    )
    print("\n=== #03 CHINESE POETRY BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
