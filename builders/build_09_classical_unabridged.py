#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build #09: Unabridged Classical Chinese Dynasty-Genre Corpora (全X朝X体 无删减分卷大词库).

Dedicated for classical poetry writing, ancient text transcription, and scholarly lookup.
Uses native C++ `opencc` CLI + 4-core multiprocessing for high-throughput conversion of
millions of classical verses, while preserving all polyphone overrides, 乾/BMP protection,
and libime binary round-trip verification.

Volumes generated under dicts/09-classical-unabridged/:
  01_xianqin_han_wei_jin_shi  — 《先秦汉魏晋南北朝诗》无删减全本
  02_quantangshi              — 《全唐诗》无删减全本 (57,607 首)
  03_quansongshi              — 《全宋诗》无删减全本 (254,248 首)
  04_quantang_wudai_ci        — 《全唐五代词》无删减全本
  05_quansongci               — 《全宋词》无删减全本 (21,053 首)
  06_quanjinyuanci            — 《全金元词》无删减全本
  07_quanyuanqu               — 《全元散曲 + 全元曲杂剧/戏文》无删减全本
  08_yuan_ming_qing_shi       — 《元诗选 + 明诗别裁集 + 清诗别裁集》元明清诗总集
  09_lidai_cifu               — 《御定历代赋汇 + 全上古三代秦汉三国六朝赋 + 全唐赋》历代辞赋全集

Each volume exports:
  - fcitx5/<vol>_chs.dict (compiled & libime_pinyindict -d round-trip verified)
  - fcitx5/<vol>_cht.dict (compiled & libime_pinyindict -d round-trip verified)
  - rime/<vol>_rime_chs_cht.zip (contains Rime .dict.yaml for both CHS & CHT, keeping files compact)
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from builders.build_03_chinese_poetry import (
    CLAUSE_SPLIT_RE,
    DUAL_READINGS,
    GONGDIAO_SET,
    POETRY_PHRASE_OVERRIDES,
    SKIP_QUPAI_MARKERS,
    clean_title,
    normalize_text,
    read_text_auto,
)
from common.ime_exporter import export_rime_yaml, write_and_compile_fcitx5
from common.pinyin_utils import (
    DRY_QIAN_CONTEXT,
    SmartPinyinConverter,
    compute_log_weight,
    is_clean_cjk,
    load_valid_syllables,
)


def batch_opencc(words: list[str], config: str) -> list[str]:
    """Convert hundreds of thousands of words in <1s using native C++ opencc CLI."""
    if not words:
        return []
    payload = "\n".join(words).encode("utf-8")
    proc = subprocess.run(
        ["opencc", "-c", config],
        input=payload,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    out = proc.stdout.decode("utf-8").splitlines()
    if len(out) != len(words):
        raise RuntimeError(f"opencc line count mismatch: {len(out)} != {len(words)}")
    return out


def protect_t2s(raw_words: list[str], simp_words: list[str]) -> list[str]:
    """Preserve 乾 (qián) outside dry context and prevent BMP -> Ext-B tofu conversions."""
    res: list[str] = []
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
                elif ord(tch) <= 0xFFFF and ord(chars[i]) > 0xFFFF:
                    chars[i] = tch
                    changed = True
            if changed:
                s = "".join(chars)
        res.append(s)
    return res


# Global worker state for multiprocessing
_WORKER_CONV: SmartPinyinConverter | None = None


def _init_worker(valid_syllables: set[str]):
    global _WORKER_CONV
    _WORKER_CONV = SmartPinyinConverter(
        phrase_overrides=POETRY_PHRASE_OVERRIDES,
        valid_syllables=valid_syllables,
    )


def _convert_chunk(chunk: list[tuple[str, str, float]]) -> list[tuple[str, str, str, float]]:
    """Worker: given [(simp, trad, weight), ...] -> [(simp, trad, py, weight), ...]."""
    assert _WORKER_CONV is not None
    conv = _WORKER_CONV
    conv._py_cache.clear()
    out: list[tuple[str, str, str, float]] = []
    for simp, trad, w in chunk:
        py = conv.to_pinyin(trad, simp)
        if not py:
            continue
        if simp.endswith("都赋") and py.endswith("dou'fu"):
            py = py[:-6] + "du'fu"
        out.append((simp, trad, py, w))
        for alt_py in DUAL_READINGS.get(simp, []):
            out.append((simp, trad, alt_py, round(w - 0.15, 4)))
    return out


def build_volume(
    vol_id: str,
    label: str,
    raw_counts: Counter[str],
    title_set: set[str],
    out_dir: Path,
    version: str,
    valid_syllables: set[str],
    pool: mp.pool.Pool,
) -> dict:
    """Convert raw term counts to CHS & CHT dicts + compressed Rime YAML zip."""
    fcitx_dir = out_dir / "fcitx5"
    rime_dir = out_dir / "rime"
    fcitx_dir.mkdir(parents=True, exist_ok=True)
    rime_dir.mkdir(parents=True, exist_ok=True)

    # Filter clean CJK 2..10 chars
    raw_items: list[tuple[str, int]] = []
    for raw, cnt in raw_counts.items():
        if is_clean_cjk(raw, 2, 10):
            raw_items.append((raw, cnt))

    raw_words = [w for w, _ in raw_items]
    simp_words = protect_t2s(raw_words, batch_opencc(raw_words, "t2s.json"))
    trad_words = batch_opencc(simp_words, "s2t.json")

    # Merge counts by simplified form (preserving highest frequency & title boost)
    merged: dict[str, tuple[str, float]] = {}  # simp -> (trad, raw_score)
    for (raw, cnt), simp, trad in zip(raw_items, simp_words, trad_words):
        if not is_clean_cjk(simp, 2, 10) or not is_clean_cjk(trad, 2, 10):
            continue
        score = float(cnt)
        if raw in title_set or simp in title_set:
            score = max(score * 3.0, 20.0)
        prev = merged.get(simp)
        if prev is None:
            merged[simp] = (trad, score)
        else:
            merged[simp] = (prev[0], prev[1] + score)

    # Calibrate weights: slightly softer ceiling (+1.05) for unabridged corpora so they
    # assist classical writing without aggressively hijacking modern everyday typing
    max_ref = max((sc for _, sc in merged.values()), default=100.0)
    max_ref = max(max_ref, 50.0)
    tasks = [
        (simp, trad, compute_log_weight(sc, max_ref=max_ref, floor=-0.75, ceil=1.05))
        for simp, (trad, sc) in merged.items()
    ]
    del raw_items, raw_words, simp_words, trad_words, merged

    # Parallel pypinyin conversion across 4 cores
    chunk_size = max(5000, math.ceil(len(tasks) / 24))
    chunks = [tasks[i:i + chunk_size] for i in range(0, len(tasks), chunk_size)]
    del tasks
    chs_map: dict[tuple[str, str], float] = {}
    cht_map: dict[tuple[str, str], float] = {}
    for res_chunk in pool.imap_unordered(_convert_chunk, chunks):
        for simp, trad, py, w in res_chunk:
            if w > chs_map.get((simp, py), -999.0):
                chs_map[(simp, py)] = w
            if w > cht_map.get((trad, py), -999.0):
                cht_map[(trad, py)] = w
    del chunks

    # Export Fcitx5 CHS & CHT binaries (round-trip verified) + Rime CHS/CHT zip
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        chs_txt = td_p / f"{vol_id}_chs.txt"
        cht_txt = td_p / f"{vol_id}_cht.txt"
        chs_dict = fcitx_dir / f"{vol_id}_chs.dict"
        cht_dict = fcitx_dir / f"{vol_id}_cht.dict"

        chs_ok, chs_skip = write_and_compile_fcitx5(chs_map, chs_txt, chs_dict)
        cht_ok, cht_skip = write_and_compile_fcitx5(cht_map, cht_txt, cht_dict)

        rime_chs = td_p / f"{vol_id}_chs.dict.yaml"
        rime_cht = td_p / f"{vol_id}_cht.dict.yaml"
        export_rime_yaml(chs_map, rime_chs, f"{vol_id}_chs", version, label)
        export_rime_yaml(cht_map, rime_cht, f"{vol_id}_cht", version, label)

        rime_zip = rime_dir / f"{vol_id}_rime_chs_cht.zip"
        with zipfile.ZipFile(rime_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(rime_chs, arcname=rime_chs.name)
            zf.write(rime_cht, arcname=rime_cht.name)

    info = {
        "vol_id": vol_id,
        "label": label,
        "chs_entries": chs_ok,
        "chs_skipped": chs_skip,
        "cht_entries": cht_ok,
        "cht_skipped": cht_skip,
        "chs_dict_mb": round(chs_dict.stat().st_size / (1024 * 1024), 2),
        "cht_dict_mb": round(cht_dict.stat().st_size / (1024 * 1024), 2),
        "rime_zip_mb": round(rime_zip.stat().st_size / (1024 * 1024), 2),
    }
    print(
        f"  [OK] {vol_id:28s} chs={chs_ok:9,d} (skip={chs_skip}) "
        f"dict={info['chs_dict_mb']:5.2f}MB  rime_zip={info['rime_zip_mb']:5.2f}MB",
        flush=True,
    )
    return info


def add_clauses(counter: Counter[str], text: str, min_len: int = 4, max_len: int = 8):
    text = normalize_text(text)
    text = re.sub(r"[（(\[【〖][^）)\]】〗]*[）)\]】〗]", "。", text)
    for seg in CLAUSE_SPLIT_RE.split(text):
        seg = seg.strip()
        if min_len <= len(seg) <= max_len and is_clean_cjk(seg, min_len, max_len):
            counter[seg] += 1


def extract_vol_01(lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《先秦汉魏晋南北朝诗》无删减全本."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    p = lit_root / "xianqin_han_wei_jin_shi.txt"
    for line in read_text_auto(p).splitlines():
        s = re.sub(r"〖[^〗]*〗", "", normalize_text(line)).strip()
        if not s:
            continue
        m = re.match(r"^【([^】]+)】", s)
        if m:
            t = clean_title(m.group(1))
            if is_clean_cjk(t, 2, 10):
                cnt[t] += 5
                titles.add(t)
            continue
        if "，" in s or "。" in s:
            if any(k in s for k in ("曰：", "按：", "云：", "案：")):
                continue
            add_clauses(cnt, s, 4, 8)
    return cnt, titles


def extract_vol_02_03(cp_root: Path, prefix: str, file_slice: slice | None = None) -> tuple[Counter[str], set[str]]:
    """《全唐诗》(poet.tang.) or 《全宋诗》(poet.song.) 无删减全本."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    tang_dir = cp_root / "全唐诗"
    files = sorted(
        tang_dir.glob(f"{prefix}*.json"),
        key=lambda p: int(m.group(1)) if (m := re.search(r"\.(\d+)\.json$", p.name)) else 0,
    )
    if file_slice is not None:
        files = files[file_slice]
    for jf in files:
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict):
                continue
            ttl = clean_title(item.get("title") or "")
            if is_clean_cjk(ttl, 2, 10) and ttl != "句":
                cnt[ttl] += 4
                titles.add(ttl)
            paras = item.get("paragraphs") or []
            if isinstance(paras, list):
                for line in paras:
                    if isinstance(line, str):
                        add_clauses(cnt, line, 4, 8)
    return cnt, titles


def extract_vol_04(lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《全唐五代词》无删减全本."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    for line in read_text_auto(lit_root / "quantang_wudai_ci.txt").splitlines():
        s = normalize_text(line)
        if not s:
            continue
        m = re.match(r"^【([^】]+)】$", s)
        if m:
            t = clean_title(m.group(1))
            if t and t != "又" and is_clean_cjk(t, 2, 8):
                cnt[t] += 6
                titles.add(t)
            continue
        if ("，" in s or "。" in s) and not any(k in s for k in ("按：", "案：", "云：", "词话")):
            add_clauses(cnt, s, 3, 8)
    return cnt, titles


def extract_vol_05(cp_root: Path) -> tuple[Counter[str], set[str]]:
    """《全宋词》无删减全本 (21,053 首)."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    for jf in sorted((cp_root / "宋词").glob("ci.song.*.json")):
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
            if is_clean_cjk(rhy, 2, 8):
                cnt[rhy] += 3
                titles.add(rhy)
            paras = item.get("paragraphs") or []
            if isinstance(paras, list):
                for line in paras:
                    if isinstance(line, str):
                        add_clauses(cnt, line, 3, 8)
    return cnt, titles


def extract_vol_06(lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《全金元词》无删减全本."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    for line in read_text_auto(lit_root / "quanjinyuan_ci.txt").splitlines():
        s = normalize_text(line)
        if not s:
            continue
        if s.startswith("○"):
            t = clean_title(s[1:])
            if is_clean_cjk(t, 2, 8):
                cnt[t] += 4
                titles.add(t)
            continue
        if ("，" in s or "。" in s) and len(s) <= 260:
            if any(k in s for k in ("案", "按：", "不知始自", "题下注", "仕元至", "进士", "号")):
                continue
            add_clauses(cnt, s, 3, 8)
    return cnt, titles


def extract_vol_07(cp_root: Path, lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《全元散曲 + 全元曲杂剧/戏文》无删减全本."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    # 7a. chinese-poetry/元曲/yuanqu.json
    yq_path = cp_root / "元曲/yuanqu.json"
    if yq_path.exists():
        for item in json.loads(yq_path.read_text(encoding="utf-8")):
            if not isinstance(item, dict):
                continue
            ttl = normalize_text(item.get("title") or "")
            for seg in re.split(r"[・·/／\s]+", ttl):
                seg = clean_title(seg)
                if is_clean_cjk(seg, 2, 8) and seg not in SKIP_QUPAI_MARKERS:
                    cnt[seg] += 3
                    titles.add(seg)
            for p in item.get("paragraphs") or []:
                if isinstance(p, str):
                    add_clauses(cnt, p, 3, 8)
    # 7b. 全元散曲 + 全元曲杂剧 + 全元曲戏文
    for fname in ("quanyuan_sanqu.txt", "quanyuanqu_zaju.txt", "quanyuanqu_xiwen.txt"):
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("☆", "○", "《")):
                continue
            if any(k in s for k in ("进士", "生卒", "～", "旦白)", "末白)", "丑白)", "净白)", "外白)")):
                continue
            m = re.match(r"^【([^】]+)】(.*)$", s)
            if m:
                br, rest = clean_title(m.group(1)), m.group(2).strip()
                if br and br not in SKIP_QUPAI_MARKERS and is_clean_cjk(br, 2, 7):
                    cnt[br] += 3
                    titles.add(br)
                if br in GONGDIAO_SET and rest:
                    qp = clean_title(re.split(r"[\s，。？！：；]+", rest)[0])
                    if is_clean_cjk(qp, 2, 7) and qp not in SKIP_QUPAI_MARKERS:
                        cnt[qp] += 3
                        titles.add(qp)
                if rest and ("，" in rest or "。" in rest):
                    add_clauses(cnt, rest, 3, 8)
            elif "，" in s or "。" in s:
                if fname == "quanyuan_sanqu.txt" and any(k in s for k in ("人，", "字", "号")):
                    continue
                add_clauses(cnt, s, 3, 8)
    return cnt, titles


def extract_vol_08(lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《元诗选 + 明诗别裁集 + 清诗别裁集》元明清诗总集."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    for fname, marker in [
        ("yuanshixuan.txt", "○"),
        ("yuanshi_biecai.txt", "【"),
        ("mingshi_biecai.txt", "【"),
        ("qingshi_biecai.txt", "○"),
    ]:
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s or s.startswith(("卷", "序", "目录", "沈德潜", "顾嗣立")):
                continue
            if marker == "【":
                m = re.match(r"^【([^】]+)】$", s)
                if m:
                    t = clean_title(m.group(1))
                    if is_clean_cjk(t, 2, 10):
                        cnt[t] += 4
                        titles.add(t)
                    continue
            else:
                if s.startswith("○"):
                    rest = clean_title(s[1:])
                    if rest and not any(c in rest for c in "，。？！") and is_clean_cjk(rest, 2, 10):
                        cnt[rest] += 4
                        titles.add(rest)
                    continue
            if ("，" in s or "。" in s) and len(s) <= 320:
                if any(k in s for k in ("讳", "座主", "此种诗", "非阿好", "按：", "诗话", "进士")):
                    continue
                add_clauses(cnt, s, 4, 8)
    return cnt, titles


def extract_vol_09(cp_root: Path, lit_root: Path) -> tuple[Counter[str], set[str]]:
    """《御定历代赋汇 + 全上古三代秦汉三国六朝赋 + 全唐赋 + 六朝文絜 + 楚辞》历代辞赋无删减全集."""
    cnt: Counter[str] = Counter()
    titles: set[str] = set()
    # 9a. 楚辞
    cc_path = cp_root / "楚辞/chuci.json"
    if cc_path.exists():
        for item in json.loads(cc_path.read_text(encoding="utf-8")):
            t = clean_title(item.get("title") or "")
            if is_clean_cjk(t, 2, 10):
                cnt[t] += 8
                titles.add(t)
            for p in item.get("content") or []:
                if isinstance(p, str):
                    add_clauses(cnt, p, 4, 8)
    # 9b. 御定历代赋汇 — ALL 3,904 Fu titles!
    fh = lit_root / "yuding_lidai_fuhui.txt"
    if fh.exists():
        for line in read_text_auto(fh).splitlines():
            s = normalize_text(line)
            m = re.match(r"^([\u4e00-\u9fff]{2,10}赋)【([^】]+)】", s)
            if m:
                t = clean_title(m.group(1))
                if is_clean_cjk(t, 2, 10):
                    cnt[t] += 8
                    titles.add(t)
    # 9c. 全上古三代秦汉三国六朝文 (◇...赋) & 全唐文 (○...赋) — ALL Fu texts!
    for fname, tmark in [("quanshanggu_wen.txt", "◇"), ("quantangwen.txt", "○")]:
        p = lit_root / fname
        if not p.exists():
            continue
        in_fu = False
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            if not s:
                continue
            if s.startswith("◎"):
                in_fu = False
                continue
            if s.startswith(tmark):
                ttl = clean_title(s[1:])
                in_fu = ttl.endswith(("赋", "辞", "骚", "七"))
                if in_fu and is_clean_cjk(ttl, 2, 10):
                    cnt[ttl] += 6
                    titles.add(ttl)
                continue
            if in_fu and ("，" in s or "。" in s):
                if any(k in s for k in ("案《", "当作", "艺文类聚", "初学记", "御览", "文选注")):
                    continue
                add_clauses(cnt, s, 4, 8)
    # 9d. 六朝文絜 + 古文观止 + 二京赋/文赋/哀江南赋
    for fname in ("liuchao_wenjie.txt", "guwenguanzhi.txt", "erjingfu.txt", "aijiangnanfu.txt", "wenfu.txt"):
        p = lit_root / fname
        if not p.exists():
            continue
        for line in read_text_auto(p).splitlines():
            s = normalize_text(line)
            m = re.match(r"^【([^】]+)】", s)
            if m:
                t = clean_title(m.group(1))
                if is_clean_cjk(t, 2, 10):
                    cnt[t] += 8
                    titles.add(t)
                continue
            if "，" in s or "。" in s:
                add_clauses(cnt, s, 4, 8)
    return cnt, titles


def main():
    parser = argparse.ArgumentParser(description="Build #09 Unabridged Classical Dynasty-Genre Dictionaries")
    parser.add_argument("--poetry-dir", required=True)
    parser.add_argument("--lit-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--version", default="2026.12.26")
    args = parser.parse_args()

    cp_root = Path(args.poetry_dir)
    lit_root = Path(args.lit_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    valid_syllables = load_valid_syllables()
    workers = min(4, os.cpu_count() or 2)
    print(f"Building #09 Unabridged Classical Corpora using {workers} workers + native opencc CLI...", flush=True)

    volumes = [
        ("01_xianqin_han_wei_jin_shi", "《先秦汉魏晋南北朝诗》无删减全本", lambda: extract_vol_01(lit_root)),
        ("02_quantangshi", "《全唐诗》无删减全本 (57,607首)", lambda: extract_vol_02_03(cp_root, "poet.tang.")),
        ("03a_quansongshi_part1", "《全宋诗·上册》无删减全本 (卷1–128, ~12.8万首)", lambda: extract_vol_02_03(cp_root, "poet.song.", slice(0, 128))),
        ("03b_quansongshi_part2", "《全宋诗·下册》无删减全本 (卷129–255, ~12.6万首)", lambda: extract_vol_02_03(cp_root, "poet.song.", slice(128, None))),
        ("04_quantang_wudai_ci", "《全唐五代词》无删减全本", lambda: extract_vol_04(lit_root)),
        ("05_quansongci", "《全宋词》无删减全本 (21,053首)", lambda: extract_vol_05(cp_root)),
        ("06_quanjinyuanci", "《全金元词》无删减全本", lambda: extract_vol_06(lit_root)),
        ("07_quanyuanqu", "《全元散曲+全元曲杂剧/戏文》无删减全本", lambda: extract_vol_07(cp_root, lit_root)),
        ("08_yuan_ming_qing_shi", "《元诗选+明诗别裁+清诗别裁》元明清诗总集", lambda: extract_vol_08(lit_root)),
        ("09_lidai_cifu", "《御定历代赋汇+全上古六朝赋+全唐赋》历代辞赋全集", lambda: extract_vol_09(cp_root, lit_root)),
    ]

    manifest_path = out_dir / "manifest.json"
    existing_manifest: dict[str, dict] = {}
    if manifest_path.exists():
        for item in json.loads(manifest_path.read_text(encoding="utf-8")):
            existing_manifest[item["vol_id"]] = item

    manifest = []
    with mp.Pool(processes=workers, initializer=_init_worker, initargs=(valid_syllables,)) as pool:
        for vol_id, label, extractor in volumes:
            chs_d = out_dir / "fcitx5" / f"{vol_id}_chs.dict"
            cht_d = out_dir / "fcitx5" / f"{vol_id}_cht.dict"
            r_z = out_dir / "rime" / f"{vol_id}_rime_chs_cht.zip"
            if chs_d.exists() and cht_d.exists() and r_z.exists() and r_z.stat().st_size > 10000:
                # Re-count entries cleanly from compiled dict via libime_pinyindict -d if not in manifest
                if vol_id in existing_manifest:
                    info = existing_manifest[vol_id]
                else:
                    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
                        tmp_p = tf.name
                    subprocess.run(["libime_pinyindict", "-d", str(chs_d), tmp_p], check=True)
                    chs_cnt = sum(1 for _ in open(tmp_p, encoding="utf-8"))
                    subprocess.run(["libime_pinyindict", "-d", str(cht_d), tmp_p], check=True)
                    cht_cnt = sum(1 for _ in open(tmp_p, encoding="utf-8"))
                    os.unlink(tmp_p)
                    info = {
                        "vol_id": vol_id, "label": label,
                        "chs_entries": chs_cnt, "chs_skipped": 0,
                        "cht_entries": cht_cnt, "cht_skipped": 0,
                        "chs_dict_mb": round(chs_d.stat().st_size / (1024 * 1024), 2),
                        "cht_dict_mb": round(cht_d.stat().st_size / (1024 * 1024), 2),
                        "rime_zip_mb": round(r_z.stat().st_size / (1024 * 1024), 2),
                    }
                print(f"  [SKIP-EXISTS] {vol_id:28s} chs={info['chs_entries']:9,d} dict={info['chs_dict_mb']:5.2f}MB", flush=True)
                manifest.append(info)
                continue
            print(f"\n>>> Extracting {vol_id} ({label})...", flush=True)
            cnt, titles = extractor()
            print(f"    raw unique terms={len(cnt):,}, titles={len(titles):,}", flush=True)
            info = build_volume(vol_id, label, cnt, titles, out_dir, args.version, valid_syllables, pool)
            manifest.append(info)
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== #09 UNABRIDGED SUMMARY ===", flush=True)
    tot_chs = sum(x["chs_entries"] for x in manifest)
    tot_mb = sum(x["chs_dict_mb"] + x["cht_dict_mb"] + x["rime_zip_mb"] for x in manifest)
    print(f"  Total volumes: {len(manifest)}, Sum CHS entries: {tot_chs:,}, Total size: {tot_mb:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
