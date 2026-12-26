#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #03: Chinese Classical Literature (诗 · 词 · 曲 · 赋) multi-IME dictionary.

Covers all four canonical genres of classical Chinese literature:
  - 诗 (Shi): 诗经, 楚辞, 古诗源, 乐府诗集, 曹操诗集, 唐诗三百首, 水墨唐诗, 千家诗,
              全唐诗/全宋诗高热度名篇名句, 蒙学, 四书五经/论语
  - 词 (Ci):  宋词三百首, 花间集, 南唐二主词, 纳兰性德词, 全宋词全量词牌与名家高热度名句
  - 曲 (Qu):  全元散曲, 元曲选 (百种杂剧剧目), chinese-poetry 元曲 (全量宫调曲牌与名家小令),
              窦娥冤/牡丹亭/桃花扇及经典戏曲名目名句
  - 赋 (Fu):  御定历代赋汇 (2,500+ 历代赋篇名), 六朝文絜 (汉魏六朝骈赋), 古文观止 (222 篇含文赋骈文),
              二京赋, 文赋, 哀江南赋, 以及洛神赋/子虚赋/上林赋/赤壁赋/阿房宫赋等传世辞赋名篇名句

Also exports per-genre Fcitx5 (.dict) + Rime (.dict.yaml) zip in others/.

Sources:
  - https://github.com/chinese-poetry/chinese-poetry (MIT License)
  - Public-domain classical Chinese anthologies (御定历代赋汇, 古文观止, 六朝文絜, 全元散曲,
    元曲选, 乐府诗集, 古诗源, 千家诗, 二京赋, 文赋, 哀江南赋, 窦娥冤, 牡丹亭, 桃花扇)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes, export_rime_yaml, write_and_compile_fcitx5
from common.pinyin_utils import SmartPinyinConverter, compute_log_weight, is_clean_cjk


# Variant/Kangxi glyph normalization before OpenCC
VARIANT_CHAR_MAP = str.maketrans({
    "厯": "历", "歴": "历", "髙": "高", "彚": "汇", "栁": "柳", "巻": "卷",
    "馀": "余", "綫": "线", "羣": "群", "峯": "峰", "牀": "床", "裏": "里",
    "閒": "闲", "嶽": "岳", "窻": "窗", "窓": "窗", "蘓": "苏", "藴": "蕴",
    "眞": "真", "値": "值", "敎": "教", "敍": "叙", "汙": "污", "濶": "阔",
    "爲": "为", "僞": "伪", "啓": "启", "敧": "敧", "逺": "远", "迴": "回",
})

POETRY_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # === 词牌 / 曲牌 / 宫调 / 乐府异读 ===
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
    "長歌行": ["chang", "ge", "xing"], "长歌行": ["chang", "ge", "xing"],
    "燕歌行": ["yan", "ge", "xing"],
    "蒿里行": ["hao", "li", "xing"],
    "從軍行": ["cong", "jun", "xing"], "从军行": ["cong", "jun", "xing"],
    "白頭吟": ["bai", "tou", "yin"], "白头吟": ["bai", "tou", "yin"],
    "飲馬長城窟行": ["yin", "ma", "chang", "cheng", "ku", "xing"],
    "饮马长城窟行": ["yin", "ma", "chang", "cheng", "ku", "xing"],
    "將進酒": ["qiang", "jin", "jiu"], "将进酒": ["qiang", "jin", "jiu"],
    "樂府": ["yue", "fu"], "乐府": ["yue", "fu"],
    "樂府詩集": ["yue", "fu", "shi", "ji"], "乐府诗集": ["yue", "fu", "shi", "ji"],
    "上邪": ["shang", "ye"],
    "陌上桑": ["mo", "shang", "sang"],
    "箜篌引": ["kong", "hou", "yin"],
    "薤露歌": ["xie", "lu", "ge"],
    "敕勒歌": ["chi", "le", "ge"],
    "孔雀東南飛": ["kong", "que", "dong", "nan", "fei"], "孔雀东南飞": ["kong", "que", "dong", "nan", "fei"],
    # 宫调 / 曲牌
    "雙調": ["shuang", "diao"], "双调": ["shuang", "diao"],
    "越調": ["yue", "diao"], "越调": ["yue", "diao"],
    "大石調": ["da", "shi", "diao"], "大石调": ["da", "shi", "diao"],
    "小石調": ["xiao", "shi", "diao"], "小石调": ["xiao", "shi", "diao"],
    "商調": ["shang", "diao"], "商调": ["shang", "diao"],
    "般涉調": ["ban", "she", "diao"], "般涉调": ["ban", "she", "diao"],
    "高平調": ["gao", "ping", "diao"], "高平调": ["gao", "ping", "diao"],
    "歇指調": ["xie", "zhi", "diao"], "歇指调": ["xie", "zhi", "diao"],
    "中呂": ["zhong", "lv"], "中吕": ["zhong", "lv"],
    "仙呂": ["xian", "lv"], "仙吕": ["xian", "lv"],
    "南呂": ["nan", "lv"], "南吕": ["nan", "lv"],
    "黃鐘": ["huang", "zhong"], "黄钟": ["huang", "zhong"],
    "正宮": ["zheng", "gong"], "正宫": ["zheng", "gong"],
    "哨遍": ["shao", "bian"],
    "折桂令": ["zhe", "gui", "ling"],
    "天淨沙": ["tian", "jing", "sha"], "天净沙": ["tian", "jing", "sha"],
    "山坡羊": ["shan", "po", "yang"],
    "朝天子": ["chao", "tian", "zi"],
    "水仙子": ["shui", "xian", "zi"],
    "沉醉東風": ["chen", "zui", "dong", "feng"], "沉醉东风": ["chen", "zui", "dong", "feng"],
    "蟾宮曲": ["chan", "gong", "qu"], "蟾宫曲": ["chan", "gong", "qu"],
    "單刀會": ["dan", "dao", "hui"], "单刀会": ["dan", "dao", "hui"],
    "竇娥冤": ["dou", "e", "yuan"], "窦娥冤": ["dou", "e", "yuan"],
    "倩女離魂": ["qian", "nv", "li", "hun"], "倩女离魂": ["qian", "nv", "li", "hun"],
    "睢景臣": ["sui", "jing", "chen"],
    "洪昇": ["hong", "sheng"],
    "王實甫": ["wang", "shi", "fu"], "王实甫": ["wang", "shi", "fu"],
    "貫雲石": ["guan", "yun", "shi"], "贯云石": ["guan", "yun", "shi"],
    "薛昂夫": ["xue", "ang", "fu"],
    "鮮于必仁": ["xian", "yu", "bi", "ren"], "鲜于必仁": ["xian", "yu", "bi", "ren"],
    # 词牌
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
    # === 辞赋与古文名篇专项异读 ===
    "阿房宮賦": ["e", "pang", "gong", "fu"], "阿房宫赋": ["e", "pang", "gong", "fu"],
    "阿房宮": ["e", "pang", "gong"], "阿房宫": ["e", "pang", "gong"],
    "阿房出": ["e", "pang", "chu"],
    "兩都賦": ["liang", "du", "fu"], "两都赋": ["liang", "du", "fu"],
    "三都賦": ["san", "du", "fu"], "三都赋": ["san", "du", "fu"],
    "東都賦": ["dong", "du", "fu"], "东都赋": ["dong", "du", "fu"],
    "西都賦": ["xi", "du", "fu"], "西都赋": ["xi", "du", "fu"],
    "南都賦": ["nan", "du", "fu"], "南都赋": ["nan", "du", "fu"],
    "蜀都賦": ["shu", "du", "fu"], "蜀都赋": ["shu", "du", "fu"],
    "吳都賦": ["wu", "du", "fu"], "吴都赋": ["wu", "du", "fu"],
    "魏都賦": ["wei", "du", "fu"], "魏都赋": ["wei", "du", "fu"],
    "洛都賦": ["luo", "du", "fu"], "洛都赋": ["luo", "du", "fu"],
    "汴都賦": ["bian", "du", "fu"], "汴都赋": ["bian", "du", "fu"],
    "皇都": ["huang", "du"],
    "東都": ["dong", "du"], "东都": ["dong", "du"],
    "西都": ["xi", "du"],
    "南都": ["nan", "du"],
    "洛都": ["luo", "du"],
    "絳都春": ["jiang", "du", "chun"], "绛都春": ["jiang", "du", "chun"],
    "客中行": ["ke", "zhong", "xing"],
    "貧交行": ["pin", "jiao", "xing"], "贫交行": ["pin", "jiao", "xing"],
    "鳴雁行": ["ming", "yan", "xing"], "鸣雁行": ["ming", "yan", "xing"],
    "鵩鳥賦": ["fu", "niao", "fu"], "鵩鸟赋": ["fu", "niao", "fu"],
    "弔屈原賦": ["diao", "qu", "yuan", "fu"], "吊屈原赋": ["diao", "qu", "yuan", "fu"],
    "長門賦": ["chang", "men", "fu"], "长门赋": ["chang", "men", "fu"],
    "馮虛御風": ["ping", "xu", "yu", "feng"], "冯虚御风": ["ping", "xu", "yu", "feng"],
    "屬予作文": ["zhu", "yu", "zuo", "wen"], "属予作文": ["zhu", "yu", "zuo", "wen"],
    "浩浩湯湯": ["hao", "hao", "shang", "shang"], "浩浩汤汤": ["hao", "hao", "shang", "shang"],
    "薄暮冥冥": ["bo", "mu", "ming", "ming"],
    "伛僂提攜": ["yu", "lv", "ti", "xie"], "伛偻提携": ["yu", "lv", "ti", "xie"],
    "山肴野蔌": ["shan", "yao", "ye", "su"],
    "觥籌交錯": ["gong", "chou", "jiao", "cuo"], "觥筹交错": ["gong", "chou", "jiao", "cuo"],
    "悄愴幽邃": ["qiao", "chuang", "you", "sui"], "悄怆幽邃": ["qiao", "chuang", "you", "sui"],
    "斗折蛇行": ["dou", "zhe", "she", "xing"],
    "命途多舛": ["ming", "tu", "duo", "chuan"],
    "落霞與孤鶩齊飛": ["luo", "xia", "yu", "gu", "wu", "qi", "fei"],
    "落霞与孤鹜齐飞": ["luo", "xia", "yu", "gu", "wu", "qi", "fei"],
    "翩若驚鴻": ["pian", "ruo", "jing", "hong"], "翩若惊鸿": ["pian", "ruo", "jing", "hong"],
    "婉若遊龍": ["wan", "ruo", "you", "long"], "婉若游龙": ["wan", "ruo", "you", "long"],
    "凌波微步": ["ling", "bo", "wei", "bu"],
    "羅襪生塵": ["luo", "wa", "sheng", "chen"], "罗袜生尘": ["luo", "wa", "sheng", "chen"],
    "樂毅": ["yue", "yi"], "乐毅": ["yue", "yi"],
    "曹劌": ["cao", "gui"], "曹刿": ["cao", "gui"],
    "范雎": ["fan", "ju"],
    "觸詟": ["chu", "zhe"], "触詟": ["chu", "zhe"],
    "樊於期": ["fan", "wu", "ji"],
    "句踐": ["gou", "jian"], "句践": ["gou", "jian"],
    "游說": ["you", "shui"], "游说": ["you", "shui"],
    "說客": ["shui", "ke"], "说客": ["shui", "ke"],
    "賈誼": ["jia", "yi"], "贾谊": ["jia", "yi"],
    "枚乘": ["mei", "sheng"],
    "王粲": ["wang", "can"],
    "庾信": ["yu", "xin"],
    "江淹": ["jiang", "yan"],
    "鮑照": ["bao", "zhao"], "鲍照": ["bao", "zhao"],
    "謝莊": ["xie", "zhuang"], "谢庄": ["xie", "zhuang"],
    "薩都剌": ["sa", "du", "la"], "萨都剌": ["sa", "du", "la"],
    # === 通用诗文高频多音词 ===
    "單于": ["chan", "yu"], "单于": ["chan", "yu"],
    "天姥": ["tian", "mu"],
    "扁舟": ["pian", "zhou"],
    "參差": ["cen", "ci"], "参差": ["cen", "ci"],
    "窈窕": ["yao", "tiao"],
    "雎鳩": ["ju", "jiu"], "雎鸠": ["ju", "jiu"],
    "蒹葭": ["jian", "jia"],
    "重陽": ["chong", "yang"], "重阳": ["chong", "yang"],
    "重門": ["chong", "men"], "重门": ["chong", "men"],
    "重華": ["chong", "hua"], "重华": ["chong", "hua"],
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
    "大宛": ["da", "yuan"],
    "月氏": ["rou", "zhi"],
    "吐蕃": ["tu", "bo"],
    "吐谷渾": ["tu", "yu", "hun"], "吐谷浑": ["tu", "yu", "hun"],
    "可汗": ["ke", "han"],
    "燕山": ["yan", "shan"],
    "燕然": ["yan", "ran"],
    "萬頃": ["wan", "qing"], "万顷": ["wan", "qing"],
    "一騎紅塵妃子笑": ["yi", "ji", "hong", "chen", "fei", "zi", "xiao"],
    "一骑红尘妃子笑": ["yi", "ji", "hong", "chen", "fei", "zi", "xiao"],
    "遠上寒山石徑斜": ["yuan", "shang", "han", "shan", "shi", "jing", "xie"],
    "远上寒山石径斜": ["yuan", "shang", "han", "shan", "shi", "jing", "xie"],
    "鄉音無改鬢毛衰": ["xiang", "yin", "wu", "gai", "bin", "mao", "shuai"],
    "乡音无改鬓毛衰": ["xiang", "yin", "wu", "gai", "bin", "mao", "shuai"],
}

DUAL_READINGS: dict[str, list[str]] = {
    "将进酒": ["jiang'jin'jiu"],
    "踏莎行": ["ta'sha'xing"],
    "扁舟": ["bian'zhou"],
    "生查子": ["sheng'cha'zi"],
    "阿房宫赋": ["a'fang'gong'fu"],
    "阿房宫": ["a'fang'gong"],
    "阿房出": ["a'fang'chu"],
    "冯虚御风": ["feng'xu'yu'feng"],
    "一骑红尘妃子笑": ["yi'qi'hong'chen'fei'zi'xiao"],
    "乡音无改鬓毛衰": ["xiang'yin'wu'gai'bin'mao'cui"],
    "远上寒山石径斜": ["yuan'shang'han'shan'shi'jing'xia"],
}

TOP_AUTHORS = {
    # 先秦汉魏六朝诗人/辞赋家
    "屈原", "宋玉", "荀况", "贾谊", "枚乘", "司马相如", "东方朔", "扬雄", "班固", "张衡",
    "蔡邕", "蔡琰", "王粲", "曹操", "曹丕", "曹植", "阮籍", "嵇康", "左思", "陆机", "潘岳",
    "陶渊明", "陶潜", "谢灵运", "鲍照", "谢朓", "谢庄", "江淹", "沈约", "庾信", "萧统", "刘勰",
    "诸葛亮", "王羲之", "郦道元", "范晔", "司马迁", "左丘明",
    # 唐五代诗人/词人/文赋家
    "王勃", "杨炯", "卢照邻", "骆宾王", "陈子昂", "张若虚", "贺知章", "张九龄", "王之涣",
    "孟浩然", "王昌龄", "王维", "李白", "高适", "岑参", "杜甫", "张继", "韦应物", "孟郊",
    "韩愈", "刘禹锡", "白居易", "柳宗元", "元稹", "贾岛", "李贺", "杜牧", "李商隐", "温庭筠",
    "韦庄", "罗隐", "皮日休", "陆龟蒙", "张籍", "王建", "常建", "刘长卿", "卢纶", "李益",
    "李煜", "冯延巳", "张志和", "皇甫松", "牛峤", "牛希济", "李璟", "鹿虔扆", "欧阳炯",
    # 宋代诗人/词人/文赋家
    "范仲淹", "晏殊", "欧阳修", "柳永", "梅尧臣", "曾巩", "王安石", "苏洵", "苏轼", "苏辙",
    "晏几道", "黄庭坚", "秦观", "周邦彦", "贺铸", "张先", "程颢", "李清照", "岳飞", "陈与义",
    "陆游", "范成大", "杨万里", "朱熹", "辛弃疾", "陈亮", "姜夔", "刘克庄", "吴文英", "文天祥",
    "林逋", "叶绍翁", "林升", "戴复古", "张炎", "王沂孙",
    # 金元明清诗/词/曲名家
    "元好问", "吴激", "蔡松年", "耶律楚材", "刘因", "赵孟頫", "虞集", "萨都剌", "张翥", "杨维桢",
    "关汉卿", "马致远", "白朴", "郑光祖", "王实甫", "张养浩", "乔吉", "张可久",
    "睢景臣", "贯云石", "卢挚", "徐再思", "张鸣善", "姚燧", "王和卿", "薛昂夫", "周德清",
    "鲜于必仁", "钟嗣成", "高明", "王冕", "高启", "刘基", "宋濂", "于谦", "唐寅", "杨慎",
    "李梦阳", "何景明", "徐渭", "王世贞", "袁宏道", "汤显祖", "冯梦龙", "归有光", "陈子龙", "夏完淳",
    "纳兰性德", "钱谦益", "吴伟业", "顾炎武", "王士祯", "朱彝尊", "赵执信", "查慎行", "厉鹗",
    "洪昇", "孔尚任", "郑燮", "袁枚", "赵翼", "黄景仁", "张问陶", "龚自珍", "魏源", "林则徐",
    "黄遵宪", "谭嗣同", "秋瑾", "王国维",
}

JINYUAN_CI_AUTHORS = {
    "元好问", "吴激", "蔡松年", "耶律楚材", "刘因", "赵孟頫", "虞集", "萨都剌",
    "张翥", "白朴", "王恽", "段克己", "段成己", "仇远", "张弘范", "卢挚", "姚燧",
}

ICONIC_FU_WORKS = {
    "子虚赋", "上林赋", "长门赋", "大人赋", "吊屈原赋", "鵩鸟赋", "两都赋", "西都赋", "东都赋",
    "二京赋", "西京赋", "东京赋", "南都赋", "归田赋", "思玄赋", "洛神赋", "登楼赋", "三都赋",
    "蜀都赋", "吴都赋", "魏都赋", "闲情赋", "秋兴赋", "芜城赋", "别赋", "恨赋", "月赋",
    "甘泉赋", "羽猎赋", "长杨赋", "幽通赋", "高唐赋", "神女赋", "风赋", "登徒子好色赋",
    "大鹏赋", "明堂赋", "阿房宫赋", "春江花月夜", "滕王阁序", "哀江南赋", "小园赋", "文赋",
}

FAMOUS_SANQU_AUTHORS = {
    "关汉卿", "马致远", "白朴", "郑光祖", "王实甫", "张养浩", "乔吉", "张可久",
    "睢景臣", "贯云石", "卢挚", "徐再思", "张鸣善", "姚燧", "王和卿", "胡祗遹",
    "冯子振", "薛昂夫", "周德清", "鲜于必仁", "刘致", "元好问", "杨果", "商衟",
    "钟嗣成", "邓玉宾", "曾瑞", "刘时中", "吴西逸", "汪元亨", "王磐", "陈铎",
}

CLAUSE_SPLIT_RE = re.compile(r"[，。？！；：、,.?!;:\s「」『』《》〈〉（）()\[\]【】·・…—\-]+")
# Known gongdiao prefixes in Yuan Qu
GONGDIAO_SET = {
    "仙吕", "中吕", "南吕", "双调", "越调", "正宫", "黄钟", "大石调", "小石调",
    "商调", "般涉调", "高平调", "歇指调", "道宫", "大石", "小石", "商角调",
}
SKIP_QUPAI_MARKERS = {"幺", "幺篇", "尾", "尾声", "煞", "煞尾", "赚煞", "收尾", "余音", "序", "目录", "总目"}


def normalize_text(s: str) -> str:
    return s.translate(VARIANT_CHAR_MAP).strip()


def clean_title(t: str) -> str:
    t = normalize_text(t)
    t = re.sub(r"[（(\[【][^）)\]】]*[）)\]】]", "", t).strip()
    t = re.sub(r"[並并]序$", "", t).strip()
    t = re.sub(r"\s+其[一二三四五六七八九十百千]+$", "", t).strip()
    return t


def read_text_auto(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="ignore")


def extract_all_literature(cp_root: Path, lit_root: Path, conv: SmartPinyinConverter):
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_term(cat: str, raw: str, weight: float, min_len: int = 2, max_len: int = 10):
        raw = normalize_text(raw)
        if not is_clean_cjk(raw, min_len, max_len):
            return
        simp = conv.to_simp(raw)
        if not is_clean_cjk(simp, min_len, max_len):
            return
        trad = conv.to_trad(simp)
        if not is_clean_cjk(trad, min_len, max_len):
            return
        py = conv.to_pinyin(trad, simp)
        if not py:
            return
        if simp.endswith("都赋") and py.endswith("dou'fu"):
            py = py[:-6] + "du'fu"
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
    genre_titles: dict[str, dict[str, float]] = defaultdict(dict)   # genre -> title -> score
    genre_verses: dict[str, dict[str, float]] = defaultdict(dict)   # genre -> verse -> score

    def record_title(genre: str, raw_title: str, score: float, max_len: int = 10):
        t = clean_title(raw_title)
        if is_clean_cjk(t, 2, max_len):
            genre_titles[genre][t] = max(genre_titles[genre].get(t, 0.0), score)

    def record_verses(genre: str, texts: list[str], boost: float, min_len: int = 4, max_len: int = 8):
        for p in texts:
            p = normalize_text(p)
            # Remove inline stage directions or parenthetical notes
            p = re.sub(r"[（(\[【][^）)\]】]*[）)\]】]", "。", p)
            for seg in CLAUSE_SPLIT_RE.split(p):
                seg = seg.strip()
                if min_len <= len(seg) <= max_len and is_clean_cjk(seg, min_len, max_len):
                    genre_verses[genre][seg] = max(genre_verses[genre].get(seg, 0.0), boost) + 0.4

    author_simp_cache: dict[str, str] = {}

    def fast_author_simp(raw_author: str) -> str:
        if not raw_author:
            return ""
        cached = author_simp_cache.get(raw_author)
        if cached is not None:
            return cached
        res = conv.to_simp(normalize_text(raw_author))
        author_simp_cache[raw_author] = res
        return res

    # =========================================================================
    # PART 1: 诗 (Shi) & 词 (Ci) from chinese-poetry + 古诗源 + 乐府诗集 + 千家诗
    # =========================================================================
    print("1/5 Extracting 诗 (Shi) & 词 (Ci) from chinese-poetry core anthologies...", flush=True)
    anthology_specs = [
        (cp_root / "全唐诗/唐诗三百首.json", "shi", 42.0),
        (cp_root / "水墨唐诗/shuimotangshi.json", "shi", 32.0),
        (cp_root / "诗经/shijing.json", "shi", 38.0),
        (cp_root / "楚辞/chuci.json", "fu", 38.0),  # 楚辞归入辞赋谱系
        (cp_root / "曹操诗集/caocao.json", "shi", 32.0),
        (cp_root / "论语/lunyu.json", "shi", 30.0),
        (cp_root / "宋词/宋词三百首.json", "ci", 42.0),
        (cp_root / "纳兰性德/纳兰性德诗集.json", "ci", 24.0),
    ]
    for path, genre, boost in anthology_specs:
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
                    record_title(genre, pt, boost)
            else:
                record_title(genre, ttl, boost)
            paras = item.get("paragraphs") or item.get("content") or item.get("para") or []
            if isinstance(paras, list):
                record_verses(genre, [x for x in paras if isinstance(x, str)], boost)

    # Mengxue (三字经, 千字文, 声律启蒙, 弟子规, 增广贤文, 幼学琼林等)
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
                    record_title("shi", obj["title"], 35.0)
                for key in ("paragraphs", "content"):
                    val = obj.get(key)
                    if isinstance(val, list):
                        for elem in val:
                            if isinstance(elem, str):
                                record_verses("shi", [elem], 20.0)
                            elif isinstance(elem, dict) and isinstance(elem.get("paragraphs"), list):
                                record_verses("shi", [x for x in elem["paragraphs"] if isinstance(x, str)], 20.0)

    # Five Dynasties (花间集, 南唐二主词) & Song Ci (all cipai + top-ranked Song Ci verses!)
    print("2/5 Extracting Song Ci, Five Dynasties & top-ranked Tang/Song poems...", flush=True)
    for jf in list((cp_root / "五代诗词").rglob("*.json")):
        if "preface" in jf.name or "author" in jf.name:
            continue
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict):
                continue
            rhy = clean_title(item.get("rhythmic") or "")
            if is_clean_cjk(rhy, 2, 7):
                cipai_cnt[rhy] += 2
            paras = item.get("paragraphs") or []
            if isinstance(paras, list):
                record_verses("ci", [x for x in paras if isinstance(x, str)], 18.0)

    # Song Ci paired with rank/ci
    for jf in sorted((cp_root / "宋词").glob("ci.song.*.json")):
        if "preface" in jf.name or "author" in jf.name:
            continue
        rank_file = cp_root / "rank/ci" / jf.name.replace("ci.song.", "ci.song.rank.")
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
            ranks = json.loads(rank_file.read_text(encoding="utf-8")) if rank_file.exists() else []
        except Exception:
            continue
        if not isinstance(data, list):
            continue
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                continue
            rhy = clean_title(item.get("rhythmic") or "")
            if is_clean_cjk(rhy, 2, 7):
                cipai_cnt[rhy] += 1
            author = fast_author_simp(item.get("author") or "")
            bd = ranks[idx].get("baidu", 0) if idx < len(ranks) and isinstance(ranks[idx], dict) else 0
            # Include high-fame Song Ci verses from major Ci poets
            if author in TOP_AUTHORS and bd >= 80000:
                paras = item.get("paragraphs") or []
                if isinstance(paras, list):
                    record_verses("ci", [x for x in paras if isinstance(x, str)], 22.0)

    # Tang & Song Poetry: major poets' titles + top-ranked Song/Tang verses
    tang_dir = cp_root / "全唐诗"
    for prefix_name in ("poet.tang.", "poet.song."):
        for jf in sorted(tang_dir.glob(f"{prefix_name}*.json")):
            rank_file = cp_root / "rank/poet" / jf.name.replace(prefix_name, f"{prefix_name}rank.")
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
                ranks = json.loads(rank_file.read_text(encoding="utf-8")) if rank_file.exists() else []
            except Exception:
                continue
            if not isinstance(data, list):
                continue
            for idx, item in enumerate(data):
                if not isinstance(item, dict):
                    continue
                author = fast_author_simp(item.get("author") or "")
                if author not in TOP_AUTHORS:
                    continue
                ttl = clean_title(item.get("title") or "")
                bd = ranks[idx].get("baidu", 0) if idx < len(ranks) and isinstance(ranks[idx], dict) else 0
                if is_clean_cjk(ttl, 2, 8) and ttl != "句":
                    if prefix_name == "poet.tang." or bd >= 20000:
                        record_title("shi", ttl, 18.0 if bd >= 100000 else 14.0)
                # Extract verses for famous Tang/Song poems (high fame + major poet)
                if bd >= 100000 and ttl and ttl != "句":
                    paras = item.get("paragraphs") or []
                    if isinstance(paras, list) and len(paras) <= 16:
                        record_verses("shi", [x for x in paras if isinstance(x, str)], 22.0)

    # 古诗源, 千家诗, 乐府诗集 (clean classical poetry texts)
    if (lit_root / "qianjiashi.txt").exists():
        for line in read_text_auto(lit_root / "qianjiashi.txt").splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("卷", "千家诗", "五言", "七言", "（", "(")):
                continue
            if len(s) <= 10 and "，" not in s and "。" not in s:
                record_title("shi", s, 32.0)
            elif "，" in s or "。" in s:
                record_verses("shi", [s], 32.0)

    if (lit_root / "gushiyuan.txt").exists():
        in_body = False
        for line in read_text_auto(lit_root / "gushiyuan.txt").splitlines():
            s = normalize_text(line)
            if not s:
                continue
            if s.startswith("卷一") and not in_body:
                # Skip TOC until second occurrence of 卷一 or first 【...】
                pass
            if s.startswith("●正文") or "击壤歌" in s:
                in_body = True
            if not in_body:
                continue
            if s.startswith(("卷", "序", "例言", "按", "注", "沈德潜")):
                continue
            if len(s) <= 8 and not any(p in s for p in "，。？！；："):
                record_title("shi", s, 26.0)
            elif any(p in s for p in "，。？！"):
                record_verses("shi", [s], 24.0)

    if (lit_root / "yuefu_shiji.txt").exists():
        for line in read_text_auto(lit_root / "yuefu_shiji.txt").splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("卷", "提要", "乐府诗集")):
                continue
            m = re.match(r"^【([^】]+)】$", s)
            if m:
                t = clean_title(m.group(1))
                if is_clean_cjk(t, 2, 8):
                    record_title("shi", t, 24.0)
                    cipai_cnt[t] += 3  # 乐府古题
            elif ("，" in s or "。" in s) and len(s) <= 120:
                # Filter out editorial prose notes (e.g. "《乐府解题》曰")
                if any(k in s for k in ("曰：", "云：", "按：", "一作", "本辞", "解题", "右一曲", "古今乐录")):
                    continue
                record_verses("shi", [s], 18.0)

    # =========================================================================
    # PART 2: 曲 (Qu — 元散曲 + 元杂剧 + 明清传奇 + 全量宫调曲牌)
    # =========================================================================
    print("3/5 Extracting 曲 (Qu — 元散曲, 元曲选, chinese-poetry 元曲, 经典戏曲)...")
    # 2a. chinese-poetry/元曲/yuanqu.json
    yq_path = cp_root / "元曲/yuanqu.json"
    if yq_path.exists():
        for item in json.loads(yq_path.read_text(encoding="utf-8")):
            if not isinstance(item, dict):
                continue
            author = conv.to_simp(normalize_text(item.get("author") or ""))
            ttl = normalize_text(item.get("title") or "")
            for seg in re.split(r"[・·/／\s]+", ttl):
                seg = clean_title(seg)
                if is_clean_cjk(seg, 2, 6) and seg not in SKIP_QUPAI_MARKERS:
                    cipai_cnt[seg] += 2
            if author in FAMOUS_SANQU_AUTHORS:
                paras = item.get("paragraphs") or []
                if isinstance(paras, list) and len(paras) <= 12:
                    record_verses("qu", [x for x in paras if isinstance(x, str)], 20.0)

    # 2b. 全元散曲 (quanyuan_sanqu.txt)
    if (lit_root / "quanyuan_sanqu.txt").exists():
        cur_author = ""
        for line in read_text_auto(lit_root / "quanyuan_sanqu.txt").splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("《全元散曲》", "○")):
                continue
            if s.startswith("☆"):
                cur_author = conv.to_simp(clean_title(s[1:]))
                continue
            # Skip author biography lines
            if cur_author and s.startswith(cur_author) and any(k in s for k in ("人，", "字", "进士", "生卒", "～", "—")):
                continue
            # 【宫调】曲牌 or 【曲牌】正文
            m = re.match(r"^【([^】]+)】(.*)$", s)
            if m:
                bracket, rest = m.group(1).strip(), m.group(2).strip()
                if bracket in GONGDIAO_SET:
                    cipai_cnt[bracket] += 10
                    # Extract qupai name from rest (before space or punctuation)
                    qp = clean_title(re.split(r"[\s，。？！：；]+", rest)[0]) if rest else ""
                    if is_clean_cjk(qp, 2, 6) and qp not in SKIP_QUPAI_MARKERS:
                        cipai_cnt[qp] += 4
                elif bracket not in SKIP_QUPAI_MARKERS:
                    qp = clean_title(bracket)
                    if is_clean_cjk(qp, 2, 6):
                        cipai_cnt[qp] += 3
                if rest and ("，" in rest or "。" in rest) and cur_author in FAMOUS_SANQU_AUTHORS:
                    record_verses("qu", [rest], 24.0)
            elif cur_author in FAMOUS_SANQU_AUTHORS and ("，" in s or "。" in s):
                record_verses("qu", [s], 24.0)

    # 2c. 元曲选 (yuanquxuan.txt) — 100 classic Yuan Zaju play titles
    if (lit_root / "yuanquxuan.txt").exists():
        lines = [normalize_text(x) for x in read_text_auto(lit_root / "yuanquxuan.txt").splitlines()]
        in_toc = False
        for s in lines[:350]:
            if "●目录" in s:
                in_toc = True
                continue
            if in_toc and (s.startswith("●") or "第一卷" in s or "卷一" in s or "楔子" in s or "共二本" in s):
                if "共二本" in s or "论" in s:
                    break
            if in_toc and s:
                if any(k in s for k in ("序", "目录", "集", "卷", "一本", "二本", "三本", "共")):
                    continue
                t = clean_title(s)
                if is_clean_cjk(t, 2, 8):
                    record_title("qu", t, 34.0)

    # 2d. Classic opera arias from 窦娥冤, 牡丹亭, 桃花扇 (extract clean 【曲牌】 aria lines only)
    for fname, play_title in [("doueyuan.txt", "窦娥冤"), ("mudanting.txt", "牡丹亭"), ("taohuashan.txt", "桃花扇")]:
        record_title("qu", play_title, 46.0)
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            m = re.match(r"^【([^】]+)】(.+)$", s)
            if not m:
                continue
            qp, aria = clean_title(m.group(1)), m.group(2).strip()
            if is_clean_cjk(qp, 2, 6) and qp not in SKIP_QUPAI_MARKERS:
                cipai_cnt[qp] += 3
            # Skip lines with spoken dialogue cues
            if any(k in aria for k in ("云：", "白：", "科）", "介）", "末", "净", "丑")):
                continue
            record_verses("qu", [aria], 22.0)

    # =========================================================================
    # PART 3: 赋 (Fu — 御定历代赋汇 + 六朝文絜 + 古文观止 + 二京赋/文赋/哀江南赋)
    # =========================================================================
    print("4/5 Extracting 赋 (Fu — 御定历代赋汇, 六朝文絜, 古文观止, 二京赋, 文赋, 哀江南赋)...")
    # 3a. 御定历代赋汇 — 2,586+ classical Fu titles from Zhou/Qin/Han to Ming!
    if (lit_root / "yuding_lidai_fuhui.txt").exists():
        for line in read_text_auto(lit_root / "yuding_lidai_fuhui.txt").splitlines():
            s = normalize_text(line)
            m = re.match(r"^([\u4e00-\u9fff]{2,10}赋)【([^】]+)】", s)
            if m:
                ftitle = clean_title(m.group(1))
                if is_clean_cjk(ftitle, 2, 10):
                    # Shorter iconic titles (2-5 chars like 赤壁赋, 洛神赋, 阿房宫赋) get higher weight
                    sc = 32.0 if len(ftitle) <= 5 else 20.0
                    record_title("fu", ftitle, sc)

    # 3b. 古文观止 (222 classic prose & Fu works — clean punctuated text!)
    if (lit_root / "guwenguanzhi.txt").exists():
        in_body = False
        cur_gw_title = ""
        for line in read_text_auto(lit_root / "guwenguanzhi.txt").splitlines():
            s = normalize_text(line)
            if not s:
                continue
            m = re.match(r"^【([^】]+)】", s)
            if m:
                in_body = True
                cur_gw_title = clean_title(m.group(1))
                if is_clean_cjk(cur_gw_title, 2, 10):
                    record_title("fu", cur_gw_title, 38.0)
                continue
            if in_body and ("，" in s or "。" in s):
                # Boost famous Fu & Pianwen works even higher
                boost = 36.0 if any(k in cur_gw_title for k in ("赋", "辞", "序", "记", "铭", "说", "表")) else 24.0
                record_verses("fu", [s], boost)

    # 3c. 六朝文絜 (Six Dynasties Fu & Pianwen — clean punctuated text!)
    if (lit_root / "liuchao_wenjie.txt").exists():
        for line in read_text_auto(lit_root / "liuchao_wenjie.txt").splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("《六朝文絜》", "卷", "○")):
                continue
            m = re.match(r"^【([^】]+)】", s)
            if m:
                t = clean_title(m.group(1))
                if is_clean_cjk(t, 2, 10):
                    record_title("fu", t, 34.0)
                continue
            if "，" in s or "。" in s:
                record_verses("fu", [s], 28.0)

    # 3d. 汉赋与六朝名赋单本 (二京赋, 哀江南赋, 文赋)
    for fname, ftitle in [("erjingfu.txt", "二京赋"), ("aijiangnanfu.txt", "哀江南赋"), ("wenfu.txt", "文赋")]:
        record_title("fu", ftitle, 44.0)
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s or len(s) <= 8:
                if s in ("西京赋", "东京赋"):
                    record_title("fu", s, 44.0)
                continue
            if "，" in s or "。" in s:
                record_verses("fu", [s], 30.0)

    # =========================================================================
    # PART 3.5: Fill All Dynasty Gaps (先秦汉魏晋南北朝 + 唐五代词 + 金元词 + 元明清诗 + 汉唐辞赋)
    # =========================================================================
    print("4.5/5 Filling dynasty gaps (先秦汉魏晋南北朝诗, 全唐五代词, 全金元词, 元/明/清诗别裁, 汉唐名赋)...", flush=True)

    # 3.5a. 先秦汉魏晋南北朝诗 (curated major pre-Tang poets + titles)
    if (lit_root / "xianqin_han_wei_jin_shi.txt").exists():
        cur_author_ok = False
        for line in read_text_auto(lit_root / "xianqin_han_wei_jin_shi.txt").splitlines():
            s = normalize_text(line)
            if not s:
                continue
            # Strip 〖...〗 commentary blocks
            s_clean = re.sub(r"〖[^〗]*〗", "", s).strip()
            if not s_clean:
                continue
            if len(s_clean) <= 5 and fast_author_simp(s_clean) in TOP_AUTHORS:
                cur_author_ok = True
                continue
            m = re.match(r"^【([^】]+)】", s_clean)
            if m:
                t = clean_title(m.group(1))
                if is_clean_cjk(t, 2, 8):
                    record_title("shi", t, 24.0)
                continue
            if cur_author_ok and ("，" in s_clean or "。" in s_clean):
                if any(k in s_clean for k in ("《", "曰：", "按：", "一作", "诗纪", "御览")):
                    s_clean = re.sub(r"[（(][^）)]*[）)]", "", s_clean)
                if not any(k in s_clean for k in ("曰：", "按：", "云：")):
                    record_verses("shi", [s_clean], 24.0)

    # 3.5b. 全唐五代词 (complete 607 KB Tang & Five Dynasties Ci)
    if (lit_root / "quantang_wudai_ci.txt").exists():
        for line in read_text_auto(lit_root / "quantang_wudai_ci.txt").splitlines():
            s = normalize_text(line)
            if not s:
                continue
            m = re.match(r"^【([^】]+)】$", s)
            if m:
                cp_t = clean_title(m.group(1))
                if cp_t and cp_t != "又" and is_clean_cjk(cp_t, 2, 7):
                    cipai_cnt[cp_t] += 3
                continue
            if ("，" in s or "。" in s) and len(s) <= 200:
                if not any(k in s for k in ("按：", "案：", "云：", "词话", "尊前集", "花间集")):
                    record_verses("ci", [s], 22.0)

    # 3.5c. 全金元词 (cipai + major Jin/Yuan Ci masters)
    if (lit_root / "quanjinyuan_ci.txt").exists():
        cur_jy_ok = False
        for line in read_text_auto(lit_root / "quanjinyuan_ci.txt").splitlines():
            s = normalize_text(line)
            if not s:
                continue
            if len(s) <= 5 and fast_author_simp(s) in JINYUAN_CI_AUTHORS:
                cur_jy_ok = True
                continue
            if s.startswith("○"):
                cp_t = clean_title(s[1:])
                if is_clean_cjk(cp_t, 2, 7):
                    cipai_cnt[cp_t] += 2
                continue
            if cur_jy_ok and ("，" in s or "。" in s) and len(s) <= 220:
                if any(k in s for k in ("案", "按：", "不知始自", "题下注", "仕元至", "字", "进士")):
                    continue
                record_verses("ci", [s], 22.0)

    # 3.5d. 元诗别裁集 + 明诗别裁集 + 清诗别裁集 (authoritative Yuan/Ming/Qing curated anthologies!)
    for fname, marker in [
        ("yuanshi_biecai.txt", "【"),
        ("mingshi_biecai.txt", "【"),
        ("qingshi_biecai.txt", "○"),
    ]:
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("卷", "序", "目录", "沈德潜", "张景星")):
                continue
            if marker == "【":
                m = re.match(r"^【([^】]+)】$", s)
                if m:
                    record_title("shi", m.group(1), 24.0)
                    continue
            else:
                if s.startswith("○"):
                    rest = s[1:].strip()
                    if not any(punc in rest for punc in "，。？！") and len(rest) <= 12:
                        record_title("shi", rest, 24.0)
                    continue
            if ("，" in s or "。" in s) and len(s) <= 260:
                if any(k in s for k in ("讳", "座主", "此种诗", "非阿好", "高阳人", "进士", "按：", "诗话")):
                    continue
                record_verses("shi", [s], 22.0)

    # 3.5e. 全上古三代秦汉三国六朝文 & 全唐文 — iconic Fu works & all Fu titles
    for fname, tmark in [("quanshanggu_wen.txt", "◇"), ("quantangwen.txt", "○")]:
        p = lit_root / fname
        if not p.exists():
            continue
        cur_is_iconic_fu = False
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s:
                continue
            if s.startswith("◎"):
                cur_is_iconic_fu = False
                continue
            if s.startswith(tmark):
                ttl = clean_title(s[1:])
                cur_is_iconic_fu = ttl in ICONIC_FU_WORKS
                if ttl.endswith("赋") and is_clean_cjk(ttl, 2, 10):
                    record_title("fu", ttl, 36.0 if cur_is_iconic_fu else 22.0)
                continue
            if cur_is_iconic_fu and ("，" in s or "。" in s):
                if any(k in s for k in ("案《", "当作", "艺文类聚", "文选", "初学记", "御览")):
                    continue
                record_verses("fu", [s], 32.0)

    # =========================================================================
    # PART 4: Iconic canonical titles & famous verses across all 4 genres
    # =========================================================================
    print("5/5 Adding curated canonical highlights across 诗·词·曲·赋...", flush=True)
    iconic_titles_by_genre = {
        "shi": [
            "静夜思", "春晓", "登鹳雀楼", "将进酒", "蜀道难", "行路难", "琵琶行", "长恨歌",
            "梦游天姥吟留别", "望岳", "春望", "茅屋为秋风所破歌", "登高", "短歌行", "长歌行",
            "燕歌行", "兵车行", "丽人行", "木兰诗", "木兰辞", "孔雀东南飞", "陌上桑", "敕勒歌",
            "题西林壁", "饮湖上初晴后雨", "惠崇春江晚景", "泊船瓜洲", "游山西村", "示儿",
            "晓出净慈寺送林子方", "观书有感", "回乡偶书", "春江花月夜", "锦瑟", "无题",
            "归园田居", "饮酒", "桃花源诗", "咏怀诗", "拟行路难", "过零丁洋", "正气歌",
            "石灰吟", "墨梅", "圆圆曲", "己亥杂诗",
        ],
        "ci": [
            "水调歌头", "念奴娇", "满江红", "沁园春", "声声慢", "永遇乐", "青玉案", "破阵子",
            "雨霖铃", "江城子", "定风波", "临江仙", "鹊桥仙", "钗头凤", "扬州慢", "渔家傲",
            "苏幕遮", "蝶恋花", "如梦令", "虞美人", "浪淘沙", "浣溪沙", "清平乐", "菩萨蛮",
            "雁丘词",
        ],
        "qu": [
            "天净沙秋思", "山坡羊潼关怀古", "潼关怀古", "高祖还乡", "窦娥冤", "西厢记",
            "汉宫秋", "梧桐雨", "赵氏孤儿", "倩女离魂", "墙头马上", "救风尘", "望江亭",
            "单刀会", "牡丹亭", "桃花扇", "长生殿", "琵琶记", "南柯记", "邯郸记", "紫钗记",
            "沉醉东风渔夫", "水仙子咏江南", "朝天子咏喇叭", "四块玉闲适", "一半儿题情",
        ],
        "fu": [
            "离骚", "九歌", "九章", "天问", "招魂", "吊屈原赋", "鵩鸟赋", "子虚赋", "上林赋",
            "长门赋", "大人赋", "高唐赋", "神女赋", "风赋", "登徒子好色赋", "两都赋", "西都赋",
            "东都赋", "二京赋", "西京赋", "东京赋", "三都赋", "蜀都赋", "吴都赋", "魏都赋",
            "归田赋", "思玄赋", "洛神赋", "登楼赋", "芜城赋", "别赋", "恨赋", "文赋",
            "闲情赋", "哀江南赋", "小园赋", "春赋", "阿房宫赋", "前赤壁赋", "后赤壁赋", "赤壁赋",
            "秋声赋", "归去来兮辞", "归去来辞", "滕王阁序", "兰亭集序", "岳阳楼记", "醉翁亭记",
            "桃花源记", "陋室铭", "爱莲说", "捕蛇者说", "小石潭记", "出师表", "陈情表", "师说",
            "春夜宴从弟桃花园序", "春夜宴桃李园序", "报任安书", "过秦论", "六国论", "昭明文选",
        ],
    }
    for g, tlist in iconic_titles_by_genre.items():
        for it in tlist:
            record_title(g, it, 48.0)

    iconic_verses_by_genre = {
        "shi": [
            "床前明月光", "疑是地上霜", "举头望明月", "低头思故乡", "春眠不觉晓", "处处闻啼鸟",
            "白日依山尽", "黄河入海流", "欲穷千里目", "更上一层楼", "海内存知己", "天涯若比邻",
            "采菊东篱下", "悠然见南山", "会当凌绝顶", "一览众山小", "天生我材必有用", "千金散尽还复来",
            "长风破浪会有时", "直挂云帆济沧海", "春风又绿江南岸", "明月何时照我还", "不识庐山真面目",
            "只缘身在此山中", "山重水复疑无路", "柳暗花明又一村", "问渠那得清如许", "为有源头活水来",
            "接天莲叶无穷碧", "映日荷花别样红", "一骑红尘妃子笑", "无人知是荔枝来", "少小离家老大回",
            "乡音无改鬓毛衰", "远上寒山石径斜", "白云生处有人家", "停车坐爱枫林晚", "霜叶红于二月花",
            "粉骨碎身浑不怕", "要留清白在人间", "不要人夸好颜色", "只留清气满乾坤",
            "落红不是无情物", "化作春泥更护花", "我劝天公重抖擞", "不拘一格降人才",
            "江山代有才人出", "各领风骚数百年",
        ],
        "ci": [
            "明月几时有", "把酒问青天", "但愿人长久", "千里共婵娟", "大江东去", "人生若只如初见",
            "众里寻他千百度", "蓦然回首", "那人却在", "灯火阑珊处", "莫等闲", "白了少年头",
            "两情若是久长时", "又岂在朝朝暮暮", "衣带渐宽终不悔", "为伊消得人憔悴",
            "寻寻觅觅", "冷冷清清", "凄凄惨惨戚戚", "十年生死两茫茫", "不思量", "自难忘",
            "问世间情是何物", "直教生死相许",
        ],
        "qu": [
            "枯藤老树昏鸦", "小桥流水人家", "古道西风瘦马", "夕阳西下", "断肠人在天涯",
            "兴百姓苦", "亡百姓苦", "峰峦如聚", "波涛如怒", "山河表里潼关路", "望西都",
            "意踌躇", "伤心秦汉经行处", "宫阙万间都做了土", "碧云天", "黄花地", "西风紧",
            "北雁南飞", "晓来谁染霜林醉", "总是离人泪", "良辰美景奈何天", "赏心乐事谁家院",
            "原来姹紫嫣红开遍", "似这般都付与断井颓垣", "情不知所起", "一往而深",
            "眼看他起朱楼", "眼看他宴宾客", "眼看他楼塌了", "地也你不分好歹何为地",
            "天也你错勘贤愚枉做天", "六月飞雪", "为善的受贫穷更命短", "造恶的享富贵又寿延",
        ],
        "fu": [
            "路漫漫其修远兮", "吾将上下而求索", "翩若惊鸿", "婉若游龙", "荣曜秋菊", "华茂春松",
            "凌波微步", "罗袜生尘", "髣髴兮若轻云之蔽月", "飘飖兮若流风之回雪",
            "六王毕", "四海一", "蜀山兀", "阿房出", "五步一楼", "十步一阁", "钩心斗角",
            "清风徐来", "水波不兴", "举酒属客", "诵明月之诗", "歌窈窕之章", "纵一苇之所如",
            "凌万顷之茫然", "冯虚御风", "浩浩乎如冯虚御风", "飘飘乎如遗世独立", "羽化而登仙",
            "寄蜉蝣于天地", "渺沧海之一粟", "哀吾生之须臾", "羡长江之无穷",
            "物华天宝", "人杰地灵", "落霞与孤鹜齐飞", "秋水共长天一色", "渔舟唱晚", "雁阵惊寒",
            "老当益壮", "宁移白首之心", "穷且益坚", "不坠青云之志", "东隅已逝", "桑榆非晚",
            "先天下之忧而忧", "后天下之乐而乐", "不以物喜", "不以己悲", "浩浩汤汤", "横无际涯",
            "气象万千", "岸芷汀兰", "郁郁青青", "醉翁之意不在酒", "在乎山水之间也",
            "黯然销魂者", "唯别而已矣", "春草碧色", "春水绿波", "送君南浦", "伤如之何",
            "诗缘情而绮靡", "赋体物而浏亮", "精骛八极", "心游万仞", "日暮途远", "人间何世",
        ],
    }
    for g, vlist in iconic_verses_by_genre.items():
        for iv in vlist:
            genre_verses[g][iv] = max(genre_verses[g].get(iv, 0.0), 49.0)

    # Convert cipai & qupai & gongdiao (freq >= 2)
    for gd in GONGDIAO_SET:
        cipai_cnt[gd] += 50
    for cp_name, cnt in cipai_cnt.items():
        if cnt >= 2:
            w = compute_log_weight(cnt * 4.0, max_ref=1000.0, floor=-0.25, ceil=1.40)
            add_term("cipai_qupai", cp_name, w, min_len=2, max_len=8)

    # Convert titles per genre
    for g, tmap in genre_titles.items():
        for ttl, sc in tmap.items():
            w = compute_log_weight(sc, max_ref=50.0, floor=-0.40, ceil=1.38)
            add_term(g, ttl, w, min_len=2, max_len=10)

    # Convert verses per genre (keep threshold crisp so quality stays high)
    for g, vmap in genre_verses.items():
        min_sc = 18.0 if g in ("shi", "ci") else 20.0
        for vs, sc in vmap.items():
            if sc >= min_sc:
                w = compute_log_weight(sc, max_ref=50.0, floor=-0.50, ceil=1.35)
                add_term(g, vs, w, min_len=3, max_len=10)

    # Add famous authors across all four genres
    for author in TOP_AUTHORS:
        add_term("author", author, 1.38, min_len=2, max_len=5)

    for k in ("shi", "ci", "qu", "fu", "cipai_qupai", "author"):
        print(f"   [{k:12s}] chs={len(cat_chs[k]):6d}, cht={len(cat_cht[k]):6d}")
    return cat_chs, cat_cht


def main():
    parser = argparse.ArgumentParser(description="Build #03 Classical Chinese 诗·词·曲·赋 multi-IME dictionaries")
    parser.add_argument("--poetry-dir", required=True, help="Path to cloned chinese-poetry repo")
    parser.add_argument("--lit-dir", required=True, help="Path to classical_lit txt directory")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.26", help="Version string")
    args = parser.parse_args()

    conv = SmartPinyinConverter(phrase_overrides=POETRY_PHRASE_OVERRIDES)
    cat_chs, cat_cht = extract_all_literature(Path(args.poetry_dir), Path(args.lit_dir), conv)

    out_dir = Path(args.out_dir)
    print("Exporting combined multi-IME formats for #03 Classical Literature (诗·词·曲·赋)...")
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=out_dir,
        prefix="chinese_poetry",
        version=args.version,
        source_desc="chinese-poetry (MIT) + Classical Public-Domain Anthologies (御定历代赋汇/古文观止/六朝文絜/全元散曲/元曲选/乐府诗集/古诗源/千家诗)",
    )

    # Also package per-genre Fcitx5 (.dict) + Rime (.dict.yaml) zip!
    tmp_dir = out_dir / "_tmp_genres"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    genre_zip = out_dir / "others/chinese_poetry_by_genre_fcitx5_rime.zip"
    genre_labels = {
        "shi": "诗 (Shi - 古诗/乐府/唐宋诗)",
        "ci": "词 (Ci - 五代/宋词/清词)",
        "qu": "曲 (Qu - 元散曲/元杂剧/戏曲)",
        "fu": "赋 (Fu - 历代辞赋/骈文/古文观止)",
        "cipai_qupai": "词牌/曲牌/宫调/乐府古题",
    }
    with zipfile.ZipFile(genre_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for genre, label in genre_labels.items():
            if not cat_chs.get(genre):
                continue
            d_txt = tmp_dir / f"classical_{genre}_chs.txt"
            d_dict = tmp_dir / f"classical_{genre}_chs.dict"
            d_yaml = tmp_dir / f"classical_{genre}_chs.dict.yaml"
            write_and_compile_fcitx5(cat_chs[genre], d_txt, d_dict)
            export_rime_yaml(
                cat_chs[genre], d_yaml, f"classical_{genre}_chs", args.version,
                f"Classical Chinese {label}",
            )
            zf.write(d_dict, arcname=f"fcitx5/classical_{genre}_chs.dict")
            zf.write(d_yaml, arcname=f"rime/classical_{genre}_chs.dict.yaml")
            d_txt.unlink()
            d_dict.unlink()
            d_yaml.unlink()
    tmp_dir.rmdir()
    print(f"   Per-genre zip: {genre_zip} ({genre_zip.stat().st_size / 1024:.1f} KB)")

    print("\n=== #03 CLASSICAL LITERATURE (诗·词·曲·赋) BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
