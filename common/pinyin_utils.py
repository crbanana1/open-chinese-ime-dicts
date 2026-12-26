# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Shared Chinese text normalization, OpenCC conversion, and libime-validated Pinyin utilities."""

from __future__ import annotations

import math
import os
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path

from opencc import OpenCC
from pypinyin import Style, lazy_pinyin, pinyin as pypinyin_full


CJK_RE = re.compile(r"^[\u4e00-\u9fff\u3400-\u4dbf]+$")
DRY_QIAN_CONTEXT = set("旱燥枯淨净糧粮濕湿脆涸魚鱼肉果菜草柴貝贝")

BASE_VALID_SYLLABLES = {
    "a", "ai", "an", "ang", "ao",
    "ba", "bai", "ban", "bang", "bao", "bei", "ben", "beng", "bi", "bian", "biao", "bie", "bin", "bing", "bo", "bu",
    "ca", "cai", "can", "cang", "cao", "ce", "cen", "ceng", "cha", "chai", "chan", "chang", "chao", "che", "chen", "cheng", "chi", "chong", "chou", "chu", "chua", "chuai", "chuan", "chuang", "chui", "chun", "chuo", "ci", "cong", "cou", "cu", "cuan", "cui", "cun", "cuo",
    "da", "dai", "dan", "dang", "dao", "de", "dei", "den", "deng", "di", "dia", "dian", "diao", "die", "ding", "diu", "dong", "dou", "du", "duan", "dui", "dun", "duo",
    "e", "ei", "en", "eng", "er",
    "fa", "fan", "fang", "fei", "fen", "feng", "fiao", "fo", "fou", "fu",
    "ga", "gai", "gan", "gang", "gao", "ge", "gei", "gen", "geng", "gong", "gou", "gu", "gua", "guai", "guan", "guang", "gui", "gun", "guo",
    "ha", "hai", "han", "hang", "hao", "he", "hei", "hen", "heng", "hm", "hng", "hong", "hou", "hu", "hua", "huai", "huan", "huang", "hui", "hun", "huo",
    "ji", "jia", "jian", "jiang", "jiao", "jie", "jin", "jing", "jiong", "jiu", "ju", "juan", "jue", "jun",
    "ka", "kai", "kan", "kang", "kao", "ke", "kei", "ken", "keng", "kong", "kou", "ku", "kua", "kuai", "kuan", "kuang", "kui", "kun", "kuo",
    "la", "lai", "lan", "lang", "lao", "le", "lei", "leng", "li", "lia", "lian", "liang", "liao", "lie", "lin", "ling", "liu", "lo", "long", "lou", "lu", "luan", "lun", "luo", "lv", "lve",
    "m", "ma", "mai", "man", "mang", "mao", "me", "mei", "men", "meng", "mi", "mian", "miao", "mie", "min", "ming", "miu", "mo", "mou", "mu",
    "n", "na", "nai", "nan", "nang", "nao", "ne", "nei", "nen", "neng", "ng", "ni", "nian", "niang", "niao", "nie", "nin", "ning", "niu", "nong", "nou", "nu", "nuan", "nun", "nuo", "nv", "nve",
    "o", "ou",
    "pa", "pai", "pan", "pang", "pao", "pei", "pen", "peng", "pi", "pian", "piao", "pie", "pin", "ping", "po", "pou", "pu",
    "qi", "qia", "qian", "qiang", "qiao", "qie", "qin", "qing", "qiong", "qiu", "qu", "quan", "que", "qun",
    "ran", "rang", "rao", "re", "ren", "reng", "ri", "rong", "rou", "ru", "rua", "ruan", "rui", "run", "ruo",
    "sa", "sai", "san", "sang", "sao", "se", "sen", "seng", "sha", "shai", "shan", "shang", "shao", "she", "shei", "shen", "sheng", "shi", "shou", "shu", "shua", "shuai", "shuan", "shuang", "shui", "shun", "shuo", "si", "song", "sou", "su", "suan", "sui", "sun", "suo",
    "ta", "tai", "tan", "tang", "tao", "te", "tei", "teng", "ti", "tian", "tiao", "tie", "ting", "tong", "tou", "tu", "tuan", "tui", "tun", "tuo",
    "wa", "wai", "wan", "wang", "wei", "wen", "weng", "wo", "wu",
    "xi", "xia", "xian", "xiang", "xiao", "xie", "xin", "xing", "xiong", "xiu", "xu", "xuan", "xue", "xun",
    "ya", "yan", "yang", "yao", "ye", "yi", "yin", "ying", "yo", "yong", "you", "yu", "yuan", "yue", "yun",
    "za", "zai", "zan", "zang", "zao", "ze", "zei", "zen", "zeng", "zha", "zhai", "zhan", "zhang", "zhao", "zhe", "zhei", "zhen", "zheng", "zhi", "zhong", "zhou", "zhu", "zhua", "zhuai", "zhuan", "zhuang", "zhui", "zhun", "zhuo", "zi", "zong", "zou", "zu", "zuan", "zui", "zun", "zuo",
}


def normalize_syllable(s: str) -> str:
    """Normalize a raw pinyin syllable into standard libime/Rime form (lv/nv/lve/nve)."""
    s = s.strip().lower()
    s = s.replace("ü", "v").replace("ǖ", "v").replace("ǘ", "v").replace("ǚ", "v").replace("ǜ", "v")
    s = "".join(
        ch for ch in unicodedata.normalize("NFD", s)
        if unicodedata.category(ch) != "Mn"
    )
    s = re.sub(r"[^a-z]", "", s)
    if s == "lue":
        s = "lve"
    elif s == "nue":
        s = "nve"
    elif s in ("jv", "qv", "xv", "yv"):
        s = s[0] + "u"
    elif s in ("jve", "qve", "xve", "yve"):
        s = s[0] + "ue"
    elif s in ("jvan", "qvan", "xvan", "yvan"):
        s = s[0] + "uan"
    elif s in ("jvn", "qvn", "xvn", "yvn"):
        s = s[0] + "un"
    return s


def load_valid_syllables() -> set[str]:
    """Load exact valid syllables from system libime sc.dict if available."""
    syllables = set(BASE_VALID_SYLLABLES)
    sc_path = Path("/usr/share/libime/sc.dict")
    if sc_path.exists():
        try:
            with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
                tmp_path = tf.name
            subprocess.run(
                ["libime_pinyindict", "-d", str(sc_path), tmp_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            with open(tmp_path, encoding="utf-8") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        for syl in parts[1].split("'"):
                            syllables.add(syl)
            os.unlink(tmp_path)
        except Exception:
            pass
    return syllables


def is_clean_cjk(s: str, min_len: int = 2, max_len: int = 12) -> bool:
    return bool(s and min_len <= len(s) <= max_len and CJK_RE.match(s))


def compute_log_weight(raw_score: float, max_ref: float, floor: float = -0.70, ceil: float = 1.45) -> float:
    """Map positive frequency/richness score to calibrated libime log10 weight."""
    if raw_score <= 0:
        return round(floor, 4)
    ratio = math.log1p(raw_score) / math.log1p(max_ref)
    ratio = max(0.0, min(1.0, ratio))
    return round(floor + ratio * (ceil - floor), 4)


class SmartPinyinConverter:
    """Reusable OpenCC + pypinyin converter with domain phrase overrides and BMP/乾 protection."""

    def __init__(
        self,
        phrase_overrides: dict[str, list[str]] | None = None,
        char_overrides_when_trad: dict[str, str] | None = None,
        valid_syllables: set[str] | None = None,
    ):
        self.valid = valid_syllables or load_valid_syllables()
        self.t2s = OpenCC("t2s")
        self.s2t = OpenCC("s2t")
        # Sort phrase overrides longest-first for greedy accurate matching
        self.phrase_overrides = sorted(
            (phrase_overrides or {}).items(),
            key=lambda kv: len(kv[0]),
            reverse=True,
        )
        self._override_map = {k: v for k, v in self.phrase_overrides if len(k) == len(v)}
        self._override_re = (
            re.compile("|".join(re.escape(k) for k, v in self.phrase_overrides if len(k) == len(v)))
            if self._override_map
            else None
        )
        self.char_overrides_when_trad = char_overrides_when_trad or {}
        self._het_cache: dict[str, set[str]] = {}
        self._py_cache: dict[tuple[str, str], str | None] = {}

    def to_simp(self, trad: str) -> str:
        s = self.t2s.convert(trad)
        if len(trad) == len(s):
            chars = list(s)
            changed = False
            for i, tch in enumerate(trad):
                # 1. Preserve 乾 (qián) outside dry-meaning context
                if tch == "乾" and chars[i] == "干":
                    left = trad[i - 1] if i > 0 else ""
                    right = trad[i + 1] if i + 1 < len(trad) else ""
                    if left not in DRY_QIAN_CONTEXT and right not in DRY_QIAN_CONTEXT:
                        chars[i] = "乾"
                        changed = True
                # 2. Prevent OpenCC from mapping readable BMP Traditional chars (e.g. 顗 in 智顗)
                #    to rare CJK Ext-B/C/D/E/F tofu chars (e.g. 𫖮)
                elif ord(tch) <= 0xFFFF and ord(chars[i]) > 0xFFFF:
                    chars[i] = tch
                    changed = True
            if changed:
                s = "".join(chars)
        return s

    def to_trad(self, simp: str) -> str:
        return self.s2t.convert(simp)

    def heteronyms(self, ch: str) -> set[str]:
        res = self._het_cache.get(ch)
        if res is not None:
            return res
        raw = pypinyin_full(ch, style=Style.NORMAL, heteronym=True, errors="ignore")
        s: set[str] = set()
        if raw and raw[0]:
            for item in raw[0]:
                ns = normalize_syllable(item)
                if ns in self.valid:
                    s.add(ns)
        self._het_cache[ch] = s
        return s

    def to_pinyin(
        self,
        trad: str,
        simp: str,
        extra_phrase_overrides: list[tuple[str, list[str]]] | None = None,
        extra_post_fn=None,
    ) -> str | None:
        cache_key = (trad, simp) if (not extra_phrase_overrides and extra_post_fn is None) else None
        if cache_key and cache_key in self._py_cache:
            return self._py_cache[cache_key]

        n = len(simp)
        raw_syls = lazy_pinyin(simp, style=Style.NORMAL, errors=lambda x: ["?"] * len(x))
        if len(raw_syls) != n:
            if cache_key:
                self._py_cache[cache_key] = None
            return None
        syls = [normalize_syllable(s) for s in raw_syls]

        # Fallback to traditional char if simplified failed
        for i, s in enumerate(syls):
            if s not in self.valid and i < len(trad):
                alt = lazy_pinyin(trad[i], style=Style.NORMAL, errors=lambda x: ["?"])
                if alt:
                    ns = normalize_syllable(alt[0])
                    if ns in self.valid:
                        syls[i] = ns

        # Preserve traditional char readings where simplified merged distinct pronunciations
        if len(trad) == n:
            for i, tch in enumerate(trad):
                if tch == "乾" and simp[i] == "乾":
                    syls[i] = "qian"
                elif tch == "幹" and syls[i] == "qian":
                    syls[i] = "gan"
                elif tch in self.char_overrides_when_trad:
                    syls[i] = self.char_overrides_when_trad[tch]

        # Apply phrase overrides (longest match first; track overridden indices so shorter rules don't clobber)
        locked = [False] * n
        if not extra_phrase_overrides and self._override_re is not None:
            for src in (trad, simp):
                if len(src) != n:
                    continue
                for m in self._override_re.finditer(src):
                    idx, end = m.start(), m.end()
                    if not any(locked[idx:end]):
                        syls[idx:end] = self._override_map[m.group(0)]
                        for k in range(idx, end):
                            locked[k] = True
        else:
            all_overrides = list(self.phrase_overrides)
            if extra_phrase_overrides:
                all_overrides = sorted(extra_phrase_overrides, key=lambda kv: len(kv[0]), reverse=True) + all_overrides
            for phrase, py_list in all_overrides:
                plen = len(phrase)
                if plen > n or plen != len(py_list):
                    continue
                for src in (trad, simp):
                    if len(src) != n:
                        continue
                    start = 0
                    while True:
                        idx = src.find(phrase, start)
                        if idx == -1:
                            break
                        if not any(locked[idx:idx + plen]):
                            syls[idx:idx + plen] = py_list
                            for k in range(idx, idx + plen):
                                locked[k] = True
                        start = idx + 1

        if extra_post_fn is not None:
            extra_post_fn(trad, simp, syls, locked)

        if not all(s in self.valid for s in syls):
            if cache_key:
                self._py_cache[cache_key] = None
            return None

        res = "'".join(syls)
        if cache_key:
            self._py_cache[cache_key] = res
        return res
