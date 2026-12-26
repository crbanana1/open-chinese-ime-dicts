#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #10: Hundred Schools of Thought & Pre-Qin/Han Classics (诸子百家与先秦经子词库).

Covers all major schools (九流十家 + 四书五经):
  - rujia         (儒家与四书五经): 论语, 孟子, 大学, 中庸, 荀子, 礼记, 尚书, 孝经, 周易, 春秋左传, 杨子法言, 孔子家语
  - daojia        (道家): 道德经, 庄子, 列子, 抱朴子
  - fajia         (法家): 韩非子, 管子, 商君书, 慎子, 邓析子
  - mojia         (墨家): 墨子
  - bingjia       (兵家): 孙子兵法, 孙膑兵法, 吴子, 司马法, 六韬, 三略, 尉缭子, 李卫公问对, 三十六计
  - zajia         (杂家与名理): 吕氏春秋, 淮南子, 尸子, 论衡, 世说新语, 颜氏家训, 文心雕龙
  - ming_zongheng (名家与纵横家): 公孙龙子, 鬼谷子, 战国策, 国语
  - nongjia       (农家): 齐民要术, 氾胜之书, 天工开物

Uses native C++ `opencc` CLI + 4-core multiprocessing for rapid build, exports all IME formats,
and packages per-school Fcitx5 (.dict) + Rime (.dict.yaml) zip under others/.

Sources:
  - NiuTrans/Classical-Modern (MIT License) https://github.com/NiuTrans/Classical-Modern
  - Public-domain Pre-Qin / Han / Six Dynasties classical Chinese texts
"""

from __future__ import annotations

import argparse
import math
import multiprocessing as mp
import os
import re
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.ime_exporter import export_all_imes, export_rime_yaml, write_and_compile_fcitx5
from common.pinyin_utils import (
    DRY_QIAN_CONTEXT,
    SmartPinyinConverter,
    compute_log_weight,
    is_clean_cjk,
    load_valid_syllables,
)


VARIANT_MAP = str.maketrans({
    "厯": "历", "歴": "历", "髙": "高", "彚": "汇", "栁": "柳", "巻": "卷",
    "馀": "余", "綫": "线", "羣": "群", "峯": "峰", "牀": "床", "裏": "里",
    "閒": "闲", "嶽": "岳", "眞": "真", "値": "值", "敎": "教", "敍": "叙",
    "爲": "为", "僞": "伪", "啓": "启", "逺": "远", "迴": "回", "説": "说",
})

CLAUSE_SPLIT_RE = re.compile(r"[，。？！；：、,.?!;:\s「」『』《》〈〉（）()\[\]【】〖〗“”‘’\"'·・…—\-]+")

ZHUZI_PHRASE_OVERRIDES: dict[str, list[str]] = {
    # 儒家与经部异读
    "論語": ["lun", "yu"], "论语": ["lun", "yu"],
    "不亦說乎": ["bu", "yi", "yue", "hu"], "不亦说乎": ["bu", "yi", "yue", "hu"],
    "吾日三省吾身": ["wu", "ri", "san", "xing", "wu", "shen"],
    "三省吾身": ["san", "xing", "wu", "shen"],
    "禮樂": ["li", "yue"], "礼乐": ["li", "yue"],
    "樂經": ["yue", "jing"], "乐经": ["yue", "jing"],
    "禮崩樂壞": ["li", "beng", "yue", "huai"], "礼崩乐坏": ["li", "beng", "yue", "huai"],
    "仁者樂山": ["ren", "zhe", "yao", "shan"], "仁者乐山": ["ren", "zhe", "yao", "shan"],
    "智者樂水": ["zhi", "zhe", "yao", "shui"], "智者乐水": ["zhi", "zhe", "yao", "shui"],
    "曾參": ["zeng", "shen"], "曾参": ["zeng", "shen"],
    "曹劌": ["cao", "gui"], "曹刿": ["cao", "gui"],
    "齊桓公": ["qi", "huan", "gong"], "齐桓公": ["qi", "huan", "gong"],
    "穀梁傳": ["gu", "liang", "zhuan"], "谷梁传": ["gu", "liang", "zhuan"],
    "公羊傳": ["gong", "yang", "zhuan"], "公羊传": ["gong", "yang", "zhuan"],
    "春秋左傳": ["chun", "qiu", "zuo", "zhuan"], "春秋左传": ["chun", "qiu", "zuo", "zhuan"],
    "大戴禮記": ["da", "dai", "li", "ji"], "大戴礼记": ["da", "dai", "li", "ji"],
    "重耳": ["chong", "er"],
    "鄭伯克段于鄢": ["zheng", "bo", "ke", "duan", "yu", "yan"],
    "郑伯克段于鄢": ["zheng", "bo", "ke", "duan", "yu", "yan"],
    "水能載舟": ["shui", "neng", "zai", "zhou"], "水能载舟": ["shui", "neng", "zai", "zhou"],
    "厚德載物": ["hou", "de", "zai", "wu"], "厚德载物": ["hou", "de", "zai", "wu"],
    "契闊": ["qi", "kuo"], "契阔": ["qi", "kuo"],
    "長幼有序": ["zhang", "you", "you", "xu"], "长幼有序": ["zhang", "you", "you", "xu"],
    # 道家异读
    "老聃": ["lao", "dan"],
    "鶡冠子": ["he", "guan", "zi"], "鹖冠子": ["he", "guan", "zi"],
    "藐姑射之山": ["miao", "gu", "ye", "zhi", "shan"],
    "朝三暮四": ["zhao", "san", "mu", "si"],
    "朝菌不知晦朔": ["zhao", "jun", "bu", "zhi", "hui", "shuo"],
    "應帝王": ["ying", "di", "wang"], "应帝王": ["ying", "di", "wang"],
    "大宗師": ["da", "zong", "shi"], "大宗师": ["da", "zong", "shi"],
    "齊物論": ["qi", "wu", "lun"], "齐物论": ["qi", "wu", "lun"],
    "養生主": ["yang", "sheng", "zhu"], "养生主": ["yang", "sheng", "zhu"],
    "逍遙遊": ["xiao", "yao", "you"], "逍遥游": ["xiao", "yao", "you"],
    "庖丁解牛": ["pao", "ding", "jie", "niu"],
    "相濡以沫": ["xiang", "ru", "yi", "mo"],
    "涸轍之鮒": ["he", "zhe", "zhi", "fu"], "涸辙之鲋": ["he", "zhe", "zhi", "fu"],
    "大音希聲": ["da", "yin", "xi", "sheng"], "大音希声": ["da", "yin", "xi", "sheng"],
    # 法家异读
    "說難": ["shui", "nan"], "说难": ["shui", "nan"],
    "五蠹": ["wu", "du"],
    "李悝": ["li", "kui"],
    "商君書": ["shang", "jun", "shu"], "商君书": ["shang", "jun", "shu"],
    "韓非子": ["han", "fei", "zi"], "韩非子": ["han", "fei", "zi"],
    "鄭人買履": ["zheng", "ren", "mai", "lv"], "郑人买履": ["zheng", "ren", "mai", "lv"],
    "買櫝還珠": ["mai", "du", "huan", "zhu"], "买椟还珠": ["mai", "du", "huan", "zhu"],
    "諱疾忌醫": ["hui", "ji", "ji", "yi"], "讳疾忌医": ["hui", "ji", "ji", "yi"],
    "倉廩實而知禮節": ["cang", "lin", "shi", "er", "zhi", "li", "jie"],
    "仓廪实而知礼节": ["cang", "lin", "shi", "er", "zhi", "li", "jie"],
    # 墨家异读
    "墨翟": ["mo", "di"],
    "非樂": ["fei", "yue"], "非乐": ["fei", "yue"],
    "公輸盤": ["gong", "shu", "ban"], "公输盘": ["gong", "shu", "ban"],
    "禽滑釐": ["qin", "gu", "li"], "禽滑厘": ["qin", "gu", "li"],
    "摩頂放踵": ["mo", "ding", "fang", "zhong"], "摩顶放踵": ["mo", "ding", "fang", "zhong"],
    # 兵家异读
    "尉繚子": ["wei", "liao", "zi"], "尉缭子": ["wei", "liao", "zi"],
    "司馬穰苴": ["si", "ma", "rang", "ju"], "司马穰苴": ["si", "ma", "rang", "ju"],
    "孫臏兵法": ["sun", "bin", "bing", "fa"], "孙膑兵法": ["sun", "bin", "bing", "fa"],
    "反間計": ["fan", "jian", "ji"], "反间计": ["fan", "jian", "ji"],
    "金蟬脫殼": ["jin", "chan", "tuo", "qiao"], "金蝉脱壳": ["jin", "chan", "tuo", "qiao"],
    "百戰不殆": ["bai", "zhan", "bu", "dai"], "百战不殆": ["bai", "zhan", "bu", "dai"],
    "六韜": ["liu", "tao"], "六韬": ["liu", "tao"],
    "三略": ["san", "lve"],
    # 杂家 / 名家 / 纵横家 / 农家异读
    "呂氏春秋": ["lv", "shi", "chun", "qiu"], "吕氏春秋": ["lv", "shi", "chun", "qiu"],
    "劉勰": ["liu", "xie"], "刘勰": ["liu", "xie"],
    "賈思勰": ["jia", "si", "xie"], "贾思勰": ["jia", "si", "xie"],
    "氾勝之書": ["fan", "sheng", "zhi", "shu"], "氾胜之书": ["fan", "sheng", "zhi", "shu"],
    "氾勝之": ["fan", "sheng", "zhi"], "氾胜之": ["fan", "sheng", "zhi"],
    "捭闔": ["bai", "he"], "捭阖": ["bai", "he"],
    "內揵": ["nei", "qian"], "内揵": ["nei", "qian"],
    "飛箝": ["fei", "qian"], "飞箝": ["fei", "qian"],
    "游說": ["you", "shui"], "游说": ["you", "shui"],
    "說客": ["shui", "ke"], "说客": ["shui", "ke"],
    "觸龍說趙太后": ["chu", "long", "shui", "zhao", "tai", "hou"],
    "触龙说赵太后": ["chu", "long", "shui", "zhao", "tai", "hou"],
    "范雎": ["fan", "ju"],
    "樂毅": ["yue", "yi"], "乐毅": ["yue", "yi"],
    "單于": ["chan", "yu"], "单于": ["chan", "yu"],
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "句踐": ["gou", "jian"], "句践": ["gou", "jian"],
    "扁舟": ["pian", "zhou"],
    "參差": ["cen", "ci"], "参差": ["cen", "ci"],
    "塞翁失馬": ["sai", "weng", "shi", "ma"], "塞翁失马": ["sai", "weng", "shi", "ma"],
    "合縱連橫": ["he", "zong", "lian", "heng"], "合纵连横": ["he", "zong", "lian", "heng"],
}

DUAL_READINGS: dict[str, list[str]] = {
    "不亦说乎": ["bu'yi'shuo'hu"],
    "仁者乐山": ["ren'zhe'le'shan"],
    "智者乐水": ["zhi'zhe'le'shui"],
    "说难": ["shuo'nan"],
    "尉缭子": ["yu'liao'zi"],
    "金蝉脱壳": ["jin'chan'tuo'ke"],
    "非乐": ["fei'le"],
    "氾胜之书": ["si'sheng'zhi'shu"],
}

# Curated high-priority book titles, philosophers, school terms, and iconic aphorisms per school
CANONICAL_TERMS: dict[str, list[str]] = {
    "rujia": [
        # 典籍与人物
        "论语", "孟子", "大学", "中庸", "四书", "五经", "四书五经", "十三经", "荀子", "礼记",
        "大戴礼记", "周礼", "仪礼", "尚书", "诗经", "周易", "易经", "春秋", "左传", "春秋左传",
        "公羊传", "谷梁传", "孝经", "孔子家语", "杨子法言", "春秋繁露", "盐铁论",
        "孔子", "孔丘", "仲尼", "孟子", "孟轲", "荀子", "荀况", "颜回", "曾参", "曾子", "子路",
        "子贡", "子夏", "子游", "子思", "子张", "宰予", "冉有", "有若", "董仲舒", "扬雄",
        "曹刿", "曹刿论战", "齐桓公", "晋文公", "郑伯克段于鄢", "自强不息", "厚德载物",
        # 核心概念与名句
        "仁义礼智信", "温良恭俭让", "忠恕之道", "中庸之道", "克己复礼", "礼崩乐坏", "礼乐制度",
        "格物致知", "诚意正心", "修身齐家", "治国平天下", "内圣外王", "性善论", "性恶论",
        "化性起伪", "隆礼重法", "有教无类", "因材施教", "教学相长", "学而不厌", "诲人不倦",
        "学而时习之", "不亦说乎", "有朋自远方来", "不亦乐乎", "人不知而不愠", "不亦君子乎",
        "吾日三省吾身", "温故而知新", "学而不思则罔", "思而不学则殆", "三人行必有我师",
        "己所不欲", "勿施于人", "见贤思齐", "君子坦荡荡", "小人长戚戚", "仁者乐山", "智者乐水",
        "朝闻道夕死可矣", "岁寒然后知松柏之后凋也", "逝者如斯夫", "不舍昼夜", "民为贵",
        "社稷次之", "君为轻", "富贵不能淫", "贫贱不能移", "威武不能屈", "生于忧患", "死于安乐",
        "得道多助", "失道寡助", "老吾老以及人之老", "幼吾幼以及人之幼", "天时不如地利",
        "地利不如人和", "穷则独善其身", "达则兼济天下", "锲而不舍", "金石可镂", "青出于蓝",
        "不积跬步", "无以至千里", "水能载舟", "亦能覆舟", "天行健", "君子以自强不息",
        "地势坤", "君子以厚德载物", "大道之行也", "天下为公",
    ],
    "daojia": [
        "道德经", "老子", "庄子", "南华真经", "列子", "冲虚真经", "文子", "通玄真经",
        "抱朴子", "鹖冠子", "黄帝四经", "老庄哲学", "黄老之学", "玄学",
        "老子", "李耳", "老聃", "庄子", "庄周", "列子", "列御寇", "杨朱", "葛洪", "王弼", "郭象",
        "道法自然", "无为而治", "无为而无不为", "上善若水", "天人合一", "齐物论", "逍遥游",
        "养生主", "人间世", "德充符", "大宗师", "应帝王", "道可道", "非常道", "名可名", "非常名",
        "玄之又玄", "众妙之门", "有无相生", "难易相成", "水利万物而不争", "大音希声", "大象无形",
        "大方无隅", "大器晚成", "千里之行", "始于足下", "祸兮福之所倚", "福兮祸之所伏",
        "治大国若烹小鲜", "天网恢恢", "疏而不漏", "知人者智", "自知者明", "胜人者有力", "自胜者强",
        "北冥有鱼", "其名为鲲", "扶摇直上九万里", "庄周梦蝶", "庖丁解牛", "游刃有余",
        "相濡以沫", "不如相忘于江湖", "螳臂当车", "朝三暮四", "井底之蛙", "望洋兴叹",
        "涸辙之鲋", "藐姑射之山", "愚公移山", "杞人忧天", "朝菌不知晦朔",
    ],
    "fajia": [
        "韩非子", "商君书", "管子", "慎子", "申子", "邓析子", "法经",
        "韩非", "商鞅", "管仲", "申不害", "慎到", "李悝", "李斯", "邓析",
        "法术势", "以法治国", "信赏必罚", "严刑峻法", "变法图强", "耕战政策", "商鞅变法",
        "孤愤", "说难", "五蠹", "显学", "内外储说", "刑过不避大臣", "赏善不遗匹夫",
        "自相矛盾", "守株待兔", "滥竽充数", "郑人买履", "买椟还珠", "讳疾忌医", "老马识途",
        "仓廪实而知礼节", "衣食足而知荣辱", "法不阿贵", "绳不挠曲", "世异则事异", "事异则备变",
    ],
    "mojia": [
        "墨子", "墨经", "墨辩", "鲁班", "公输盘", "墨翟", "禽滑厘", "巨子", "墨侠",
        "兼爱", "非攻", "尚贤", "尚同", "节用", "节葬", "天志", "明鬼", "非乐", "非命",
        "兼爱非攻", "尚贤尚同", "摩顶放踵", "墨守成规", "兼相爱", "交相利", "三表法",
    ],
    "bingjia": [
        "孙子兵法", "孙膑兵法", "吴子", "吴子兵法", "司马法", "六韬", "三略", "尉缭子",
        "李卫公问对", "武经七书", "三十六计", "百战奇略", "太白阴经",
        "孙武", "孙膑", "吴起", "司马穰苴", "尉缭", "姜太公", "黄石公", "李靖",
        "始计篇", "作战篇", "谋攻篇", "军形篇", "兵势篇", "虚实篇", "军争篇", "九变篇",
        "行军篇", "地形篇", "九地篇", "火攻篇", "用间篇",
        "知己知彼", "百战不殆", "不战而屈人之兵", "兵者诡道也", "攻其无备", "出其不意",
        "兵贵神速", "其疾如风", "其徐如林", "侵掠如火", "不动如山", "运筹帷幄", "决胜千里",
        "瞒天过海", "围魏救赵", "借刀杀人", "以逸待劳", "趁火打劫", "声东击西", "无中生有",
        "暗度陈仓", "隔岸观火", "笑里藏刀", "李代桃僵", "顺手牵羊", "打草惊蛇", "借尸还魂",
        "调虎离山", "欲擒故纵", "抛砖引玉", "擒贼擒王", "釜底抽薪", "混水摸鱼", "金蝉脱壳",
        "关门捉贼", "远交近攻", "假途伐虢", "偷梁换柱", "指桑骂槐", "假痴不癫", "上屋抽梯",
        "树上开花", "反客为主", "美人计", "空城计", "反间计", "苦肉计", "连环计", "走为上计",
    ],
    "zajia": [
        "吕氏春秋", "淮南子", "尸子", "论衡", "世说新语", "颜氏家训", "文心雕龙", "说苑", "新序", "晏子春秋",
        "吕不韦", "刘安", "尸佼", "王充", "刘义庆", "颜之推", "刘勰", "刘向", "晏婴",
        "流水不腐", "户枢不蠹", "刻舟求剑", "掩耳盗铃", "竭泽而渔", "塞翁失马", "焉知非福",
        "橘生淮南则为橘", "生于淮北则为枳", "一字千金", "悬书国门", "疾虚妄",
        "德行", "言语", "政事", "文学", "方正", "雅量", "识鉴", "赏誉", "品藻", "规箴",
        "捷悟", "夙惠", "豪爽", "容止", "自新", "企羡", "伤逝", "栖逸", "贤媛", "术解",
        "巧艺", "宠礼", "任诞", "简傲", "排调", "轻诋", "假谲", "黜免", "俭啬", "汰侈",
    ],
    "ming_zongheng": [
        "公孙龙子", "尹文子", "鬼谷子", "战国策", "国语", "名家", "纵横家", "九流十家", "诸子百家",
        "公孙龙", "惠施", "尹文", "鬼谷子", "苏秦", "张仪", "范雎", "蔡泽", "毛遂", "邹忌", "触龙",
        "白马非马", "白马论", "指物论", "通变论", "坚白论", "名实论", "坚白同异", "离坚白", "合同异",
        "合纵连横", "连横合纵", "纵横捭阖", "捭阖", "反应", "内揵", "抵巇", "飞箝", "忤合", "揣篇", "摩篇",
        "游说", "说客", "触龙说赵太后", "邹忌讽齐王纳谏", "画蛇添足", "狐假虎威", "惊弓之鸟",
        "南辕北辙", "亡羊补牢", "鹬蚌相争", "渔翁得利", "千金市骨", "毛遂自荐", "完璧归赵",
    ],
    "nongjia": [
        "齐民要术", "氾胜之书", "天工开物", "农政全书", "农桑辑要", "王氏农书", "神农本草经",
        "许行", "氾胜之", "贾思勰", "王祯", "徐光启", "宋应星",
        "重农抑商", "精耕细作", "因地制宜", "顺天应时", "二十四节气", "代田法", "区田法",
    ],
}

SCHOOL_LABELS = {
    "rujia": "儒家与四书五经 (Confucianism & Jingbu)",
    "daojia": "道家 (Daoism: 老子/庄子/列子/抱朴子)",
    "fajia": "法家 (Legalism: 韩非子/管子/商君书/慎子)",
    "mojia": "墨家 (Mohism: 墨子)",
    "bingjia": "兵家 (Military: 孙子/孙膑/吴子/六韬/三略/三十六计)",
    "zajia": "杂家与名理 (Eclectics: 吕氏春秋/淮南子/论衡/世说新语/文心雕龙)",
    "ming_zongheng": "名家与纵横家 (Logicians & Diplomats: 公孙龙子/鬼谷子/战国策/国语)",
    "nongjia": "农家 (Agriculturalism: 齐民要术/氾胜之书/天工开物)",
}


def normalize_text(s: str) -> str:
    return s.translate(VARIANT_MAP).strip()


def batch_opencc(words: list[str], config: str) -> list[str]:
    if not words:
        return []
    proc = subprocess.run(
        ["opencc", "-c", config],
        input="\n".join(words).encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    out = proc.stdout.decode("utf-8").splitlines()
    if len(out) != len(words):
        raise RuntimeError(f"opencc mismatch: {len(out)} != {len(words)}")
    return out


def protect_t2s(raw_words: list[str], simp_words: list[str]) -> list[str]:
    res = []
    for raw, s in zip(raw_words, simp_words):
        if len(raw) == len(s):
            chars = list(s)
            changed = False
            for i, tch in enumerate(raw):
                if tch == "乾" and chars[i] == "干":
                    left = raw[i - 1] if i > 0 else ""
                    right = raw[i + 1] if i + 1 < len(raw) else ""
                    if left not in DRY_QIAN_CONTEXT and right not in DRY_QIAN_CONTEXT:
                        chars[i] = "乾"
                        changed = True
                elif tch == "氾" and chars[i] == "泛" and raw[i:i + 3] in ("氾胜之", "氾勝之"):
                    chars[i] = "氾"
                    changed = True
                elif ord(tch) <= 0xFFFF and ord(chars[i]) > 0xFFFF:
                    chars[i] = tch
                    changed = True
            if changed:
                s = "".join(chars)
        res.append(s)
    return res


_WORKER_CONV: SmartPinyinConverter | None = None


def _init_worker(valid_syllables: set[str]):
    global _WORKER_CONV
    _WORKER_CONV = SmartPinyinConverter(
        phrase_overrides=ZHUZI_PHRASE_OVERRIDES,
        valid_syllables=valid_syllables,
    )


def _convert_chunk(chunk: list[tuple[str, str, str, float]]) -> list[tuple[str, str, str, str, float]]:
    assert _WORKER_CONV is not None
    conv = _WORKER_CONV
    conv._py_cache.clear()
    out = []
    for school, simp, trad, w in chunk:
        py = conv.to_pinyin(trad, simp)
        if not py:
            continue
        out.append((school, simp, trad, py, w))
        for alt_py in DUAL_READINGS.get(simp, []):
            out.append((school, simp, trad, alt_py, round(w - 0.15, 4)))
    return out


def extract_school_corpora(data_root: Path) -> tuple[dict[str, Counter[str]], dict[str, set[str]]]:
    school_counts: dict[str, Counter[str]] = defaultdict(Counter)
    school_boosts: dict[str, set[str]] = defaultdict(set)

    # 1. Seed canonical high-priority terms for each school
    for school, terms in CANONICAL_TERMS.items():
        for t in terms:
            nt = normalize_text(t)
            if is_clean_cjk(nt, 2, 12):
                school_counts[school][nt] += 50
                school_boosts[school].add(nt)

    # 2. Extract chapter titles & clean 4..8 char classical clauses from all punctuated books
    for school in SCHOOL_LABELS:
        sdir = data_root / school
        if not sdir.exists():
            continue
        book_cnt = 0
        for p in sorted(sdir.glob("*.txt")):
            raw_txt = p.read_text(encoding="utf-8-sig", errors="ignore")
            n = max(len(raw_txt), 1)
            punc_ratio = sum(raw_txt.count(c) for c in "，。？！；：、") / n
            if punc_ratio < 0.03:
                # Skip unpunctuated Siku Quanshu dumps
                continue
            book_cnt += 1
            for line in raw_txt.splitlines():
                s = normalize_text(line)
                if not s:
                    continue
                # Chapter title markers: 【...】 or short standalone heading
                m = re.match(r"^【([^】]+)】$", s)
                if m:
                    ct = re.sub(r"第[一二三四五六七八九十百千零〇\d]+[篇章卷节]*$", "", m.group(1)).strip()
                    ct = re.sub(r"^卷[一二三四五六七八九十百千零〇\d]+\s*", "", ct).strip()
                    if is_clean_cjk(ct, 2, 10):
                        school_counts[school][ct] += 15
                        school_boosts[school].add(ct)
                    continue
                if len(s) <= 10 and not any(c in s for c in "，。？！；："):
                    ct = re.sub(r"第[一二三四五六七八九十百千零〇\d]+[篇章卷节]*$", "", s).strip()
                    if is_clean_cjk(ct, 2, 8) and not ct.startswith(("卷", "序", "目录", "钦定")):
                        school_counts[school][ct] += 10
                        school_boosts[school].add(ct)
                    continue
                # Skip obvious commentary / Siku editorial lines
                if any(k in s for k in ("总纂官", "钦定四库", "【臣】", "注曰：", "疏曰：", "按：", "案：")):
                    continue
                s_clean = re.sub(r"[（(\[【〖][^）)\]】〗]*[）)\]】〗]", "。", s)
                for seg in CLAUSE_SPLIT_RE.split(s_clean):
                    seg = seg.strip()
                    # Prefer concise, rhythmic 4-8 character aphorisms/clauses
                    if 4 <= len(seg) <= 8 and is_clean_cjk(seg, 4, 8):
                        school_counts[school][seg] += 1
        print(f"  [{school:14s}] books={book_cnt:2d}, raw_unique={len(school_counts[school]):7,d}", flush=True)

    return school_counts, school_boosts


def main():
    parser = argparse.ArgumentParser(description="Build #10 Hundred Schools of Thought multi-IME dictionaries")
    parser.add_argument("--data-dir", required=True, help="Path to zhuzi_classics directory")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--version", default="2026.12.26", help="Version string")
    args = parser.parse_args()

    data_root = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("1/3 Extracting texts from 8 Hundred Schools corpora...", flush=True)
    school_counts, school_boosts = extract_school_corpora(data_root)

    # Batch native opencc across all schools
    print("2/3 Batch OpenCC + 4-core Pinyin conversion with Zhuzi polyphone overrides...", flush=True)
    all_raw = sorted({w for cnt in school_counts.values() for w in cnt if is_clean_cjk(w, 2, 12)})
    all_simp = protect_t2s(all_raw, batch_opencc(all_raw, "t2s.json"))
    all_trad = batch_opencc(all_simp, "s2t.json")
    raw_to_st = dict(zip(all_raw, zip(all_simp, all_trad)))

    tasks: list[tuple[str, str, str, float]] = []
    for school, cnt in school_counts.items():
        merged: dict[str, tuple[str, float]] = {}
        boosts = school_boosts[school]
        for raw, c in cnt.items():
            st = raw_to_st.get(raw)
            if not st:
                continue
            simp, trad = st
            if not is_clean_cjk(simp, 2, 12) or not is_clean_cjk(trad, 2, 12):
                continue
            sc = float(c)
            if raw in boosts or simp in boosts:
                sc = max(sc * 4.0, 40.0)
            prev = merged.get(simp)
            merged[simp] = (trad, sc) if prev is None else (prev[0], prev[1] + sc)
        max_ref = max((sc for _, sc in merged.values()), default=100.0)
        for simp, (trad, sc) in merged.items():
            w = compute_log_weight(sc, max_ref=max(max_ref, 80.0), floor=-0.55, ceil=1.35)
            tasks.append((school, simp, trad, w))

    valid_syllables = load_valid_syllables()
    workers = min(4, os.cpu_count() or 2)
    chunk_size = max(4000, math.ceil(len(tasks) / 16))
    chunks = [tasks[i:i + chunk_size] for i in range(0, len(tasks), chunk_size)]

    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    with mp.Pool(processes=workers, initializer=_init_worker, initargs=(valid_syllables,)) as pool:
        for res_chunk in pool.imap_unordered(_convert_chunk, chunks):
            for school, simp, trad, py, w in res_chunk:
                if w > cat_chs[school].get((simp, py), -999.0):
                    cat_chs[school][(simp, py)] = w
                if w > cat_cht[school].get((trad, py), -999.0):
                    cat_cht[school][(trad, py)] = w

    for sc in SCHOOL_LABELS:
        print(f"  [final {sc:14s}] chs={len(cat_chs[sc]):7,d}, cht={len(cat_cht[sc]):7,d}", flush=True)

    print("3/3 Exporting all IME formats + per-school Fcitx5/Rime split zip...", flush=True)
    stats = export_all_imes(
        cat_chs=cat_chs,
        cat_cht=cat_cht,
        out_dir=out_dir,
        prefix="zhuzi_classics",
        version=args.version,
        source_desc="Hundred Schools of Thought & Pre-Qin/Han Classics (NiuTrans/Classical-Modern MIT + Public-Domain Classics)",
    )

    tmp_dir = out_dir / "_tmp_schools"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    school_zip = out_dir / "others/zhuzi_classics_by_school_fcitx5_rime.zip"
    with zipfile.ZipFile(school_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for sc, lbl in SCHOOL_LABELS.items():
            if not cat_chs.get(sc):
                continue
            d_txt = tmp_dir / f"zhuzi_{sc}_chs.txt"
            d_dict = tmp_dir / f"zhuzi_{sc}_chs.dict"
            d_yaml = tmp_dir / f"zhuzi_{sc}_chs.dict.yaml"
            write_and_compile_fcitx5(cat_chs[sc], d_txt, d_dict)
            export_rime_yaml(cat_chs[sc], d_yaml, f"zhuzi_{sc}_chs", args.version, f"Zhuzi {lbl}")
            zf.write(d_dict, arcname=f"fcitx5/zhuzi_{sc}_chs.dict")
            zf.write(d_yaml, arcname=f"rime/zhuzi_{sc}_chs.dict.yaml")
            d_txt.unlink()
            d_dict.unlink()
            d_yaml.unlink()
    tmp_dir.rmdir()
    print(f"  Per-school zip: {school_zip} ({school_zip.stat().st_size / (1024*1024):.2f} MB)", flush=True)

    print("\n=== #10 ZHUZI CLASSICS BUILD STATS ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
