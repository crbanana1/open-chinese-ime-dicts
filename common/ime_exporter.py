# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Unified multi-IME dictionary compiler and exporter for open-chinese-ime-dicts.

Exports any curated dictionary into:
1. Fcitx5 / Fcitx5 for Android (libime .dict binary + .txt) — Simplified & Traditional
2. Rime (.dict.yaml for rime-ice, luna_pinyin, Weasel, Squirrel, Trime, Hamster) — Simplified & Traditional
3. Windows 10/11 Microsoft Pinyin (.dat, mschxudp binary, capped at 20,000 entries)
4. Gboard Personal Dictionary (.zip containing dictionary.txt, capped at 30,000 + full if larger)
5. macOS / iOS Built-in Pinyin Text Replacement (.plist XML, top 5,000 entries)
6. Sogou (GBK), QQ (UTF-16LE), Baidu (UTF-16LE) text dictionaries (zipped)
7. Universal UTF-8 TSV (word, pinyin, weight, category) for imewlconverter
"""

from __future__ import annotations

import plistlib
import struct
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path


EPOCH_2000_UNIX = 946684800
REPO_URL = "https://github.com/crbanana1/open-chinese-ime-dicts"


def weight_to_int(w: float, min_w: float = -0.80, max_w: float = 1.50, lo: int = 10, hi: int = 2000) -> int:
    t = max(0.0, min(1.0, (w - min_w) / (max_w - min_w)))
    val = lo * ((hi / lo) ** t)
    return max(lo, min(hi, int(round(val))))


def write_and_compile_fcitx5(
    entries: dict[tuple[str, str], float],
    txt_path: Path,
    dict_path: Path,
) -> tuple[int, int]:
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    sorted_items = sorted(entries.items(), key=lambda kv: (kv[0][1], -kv[1], kv[0][0]))
    with open(txt_path, "w", encoding="utf-8", newline="\n") as f:
        for (word, py), weight in sorted_items:
            f.write(f"{word} {py} {weight:.4f}\n")

    res = subprocess.run(["libime_pinyindict", str(txt_path), str(dict_path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"libime_pinyindict failed for {txt_path}: {res.stderr}")
    skipped = res.stderr.count("Skipped line")

    # Round-trip verify binary integrity
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
        tmp_dec = Path(tf.name)
    try:
        subprocess.run(["libime_pinyindict", "-d", str(dict_path), str(tmp_dec)], check=True, capture_output=True)
        n_dec = sum(1 for _ in open(tmp_dec, encoding="utf-8"))
        if n_dec != len(sorted_items) - skipped:
            raise RuntimeError(f"Round-trip mismatch for {dict_path}: expected {len(sorted_items) - skipped}, got {n_dec}")
    finally:
        if tmp_dec.exists():
            tmp_dec.unlink()

    return len(sorted_items), skipped


def export_rime_yaml(
    entries: dict[tuple[str, str], float],
    out_path: Path,
    dict_name: str,
    version: str,
    source_desc: str,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0]))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "# Rime dictionary\n"
            "# encoding: utf-8\n"
            "# SPDX-License-Identifier: LicenseRef-MITNC-1.1\n"
            f"# Source: {source_desc}\n"
            f"# Repo: {REPO_URL}\n"
            "---\n"
            f"name: {dict_name}\n"
            f'version: "{version}"\n'
            "sort: by_weight\n"
            "use_preset_vocabulary: false\n"
            "...\n"
        )
        for (word, py), w in ranked:
            f.write(f"{word}\t{py.replace(chr(39), ' ')}\t{weight_to_int(w)}\n")
    return len(ranked)


def export_mspinyin_dat(
    entries: dict[tuple[str, str], float],
    out_path: Path,
    max_entries: int = 20000,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0]))

    seen: set[tuple[str, str]] = set()
    counters: dict[str, int] = {}
    accepted: list[tuple[str, str, int]] = []
    for (word, py), _ in ranked:
        if len(accepted) >= max_entries:
            break
        if not word or len(word) > 64 or not py or len(py) > 32:
            continue
        if not all(c == "'" or ("a" <= c <= "z") for c in py):
            continue
        if (py, word) in seen:
            continue
        pos = counters.get(py, 0) + 1
        if pos > 255:
            continue
        seen.add((py, word))
        counters[py] = pos
        accepted.append((py, word, pos))

    now_unix = int(time.time())
    rec_ts = max(0, now_unix - EPOCH_2000_UNIX)
    record_header_size = 16

    offsets: list[int] = []
    cur_off = 0
    encoded_records: list[bytes] = []
    for code, word, pos in accepted:
        code_b = code.encode("utf-16-le") + b"\x00\x00"
        word_b = word.encode("utf-16-le") + b"\x00\x00"
        rec = struct.pack(
            "<IHBBII",
            0x00100010,
            record_header_size + len(code_b),
            pos,
            0x06,
            0,
            rec_ts,
        ) + code_b + word_b
        offsets.append(cur_off)
        cur_off += len(rec)
        encoded_records.append(rec)

    header_size = 0x40
    offset_table_bytes = struct.pack(f"<{len(offsets)}I", *offsets) if offsets else b""
    records_start = header_size + len(offset_table_bytes)
    total_size = records_start + cur_off

    header = (
        b"mschxudp"
        + struct.pack(
            "<IIIIIII",
            0x00600002,
            1,
            header_size,
            records_start,
            total_size,
            len(accepted),
            now_unix,
        )
        + b"\x00" * 28
    )
    with open(out_path, "wb") as f:
        f.write(header)
        f.write(offset_table_bytes)
        for rec in encoded_records:
            f.write(rec)

    # Verify binary header & file size
    blob = out_path.read_bytes()
    assert blob[:8] == b"mschxudp"
    _, _, off_s, rec_s, f_sz, cnt, _ = struct.unpack_from("<IIIIIII", blob, 8)
    assert f_sz == len(blob) and cnt == len(accepted) and off_s == 0x40 and rec_s == 0x40 + 4 * cnt
    return len(accepted)


def export_gboard_zip(
    entries: dict[tuple[str, str], float],
    out_path: Path,
    lang_tag: str = "zh-CN",
    max_entries: int | None = 30000,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0]))
    if max_entries is not None:
        ranked = ranked[:max_entries]

    lines = ["# Gboard Dictionary version:1"]
    seen: set[tuple[str, str]] = set()
    count = 0
    for (word, py), _ in ranked:
        flat = py.replace("'", "")
        if not flat or (flat, word) in seen:
            continue
        seen.add((flat, word))
        lines.append(f"{flat}\t{word}\t{lang_tag}")
        count += 1

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("dictionary.txt", ("\n".join(lines) + "\n").encode("utf-8"))
    return count


def export_macos_plist(
    entries: dict[tuple[str, str], float],
    out_path: Path,
    max_entries: int = 5000,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0]))
    items: list[dict[str, str]] = []
    seen_shortcuts: set[str] = set()
    for (word, py), _ in ranked:
        if len(items) >= max_entries:
            break
        sc = py.replace("'", "")
        if not sc or sc in seen_shortcuts:
            continue
        seen_shortcuts.add(sc)
        items.append({"phrase": word, "shortcut": sc})

    with open(out_path, "wb") as f:
        plistlib.dump(items, f, fmt=plistlib.FMT_XML, sort_keys=False)
    # Verify round-trip XML parse
    assert len(plistlib.loads(out_path.read_bytes())) == len(items)
    return len(items)


def export_sogou_qq_baidu_zip(
    entries: dict[tuple[str, str], float],
    out_zip: Path,
    prefix: str,
) -> dict[str, int]:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0]))

    sogou_lines: list[str] = []
    for (word, py), _ in ranked:
        try:
            word.encode("gbk")
        except UnicodeEncodeError:
            continue
        sogou_lines.append(f"'{py} {word}")

    qq_lines = [f"{py} {word} {weight_to_int(w)}" for (word, py), w in ranked]
    baidu_lines = [f"{word}\t{py}'\t{weight_to_int(w)}" for (word, py), w in ranked]

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr(f"{prefix}_sogou_chs.txt", ("\r\n".join(sogou_lines) + "\r\n").encode("gbk"))
        zf.writestr(f"{prefix}_qq_chs.txt", ("\r\n".join(qq_lines) + "\r\n").encode("utf-16"))
        zf.writestr(f"{prefix}_baidu_chs.txt", ("\r\n".join(baidu_lines) + "\r\n").encode("utf-16"))

    return {"sogou": len(sogou_lines), "qq": len(qq_lines), "baidu": len(baidu_lines)}


def export_universal_tsv_zip(
    cat_chs: dict[str, dict[tuple[str, str], float]],
    cat_cht: dict[str, dict[tuple[str, str], float]],
    out_zip: Path,
    prefix: str,
) -> tuple[int, int]:
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    def build_tsv(cat_map: dict[str, dict[tuple[str, str], float]]) -> tuple[bytes, int]:
        merged: dict[tuple[str, str], tuple[float, set[str]]] = {}
        for cat, emap in cat_map.items():
            for k, w in emap.items():
                if k not in merged:
                    merged[k] = (w, {cat})
                else:
                    pw, cs = merged[k]
                    cs.add(cat)
                    merged[k] = (max(pw, w), cs)
        ranked = sorted(merged.items(), key=lambda kv: (-kv[1][0], kv[0][1], kv[0][0]))
        lines = ["word\tpinyin\tweight\tcategory"]
        for (word, py), (w, cs) in ranked:
            lines.append(f"{word}\t{py}\t{weight_to_int(w)}\t{','.join(sorted(cs))}")
        return ("\n".join(lines) + "\n").encode("utf-8"), len(ranked)

    b_chs, n_chs = build_tsv(cat_chs)
    b_cht, n_cht = build_tsv(cat_cht)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr(f"{prefix}_universal_chs.tsv", b_chs)
        zf.writestr(f"{prefix}_universal_cht.tsv", b_cht)
    return n_chs, n_cht


def merge_categories(cat_map: dict[str, dict[tuple[str, str], float]]) -> dict[tuple[str, str], float]:
    merged: dict[tuple[str, str], float] = {}
    for emap in cat_map.values():
        for k, w in emap.items():
            if w > merged.get(k, -999.0):
                merged[k] = w
    return merged


def export_all_imes(
    cat_chs: dict[str, dict[tuple[str, str], float]],
    cat_cht: dict[str, dict[tuple[str, str], float]],
    out_dir: Path,
    prefix: str,
    version: str,
    source_desc: str,
) -> dict:
    """Compile and export a full multi-IME bundle into out_dir."""
    all_chs = merge_categories(cat_chs)
    all_cht = merge_categories(cat_cht)

    stats: dict = {}

    # 1. Fcitx5 (libime .dict + .txt)
    fc_dir = out_dir / "fcitx5"
    n_fc_s, sk_s = write_and_compile_fcitx5(all_chs, fc_dir / f"{prefix}_chs.txt", fc_dir / f"{prefix}_chs.dict")
    n_fc_t, sk_t = write_and_compile_fcitx5(all_cht, fc_dir / f"{prefix}_cht.txt", fc_dir / f"{prefix}_cht.dict")
    stats["fcitx5_chs"] = (n_fc_s, sk_s)
    stats["fcitx5_cht"] = (n_fc_t, sk_t)

    # 2. Rime (.dict.yaml)
    rm_dir = out_dir / "rime"
    stats["rime_chs"] = export_rime_yaml(all_chs, rm_dir / f"{prefix}_chs.dict.yaml", f"{prefix}_chs", version, source_desc)
    stats["rime_cht"] = export_rime_yaml(all_cht, rm_dir / f"{prefix}_cht.dict.yaml", f"{prefix}_cht", version, source_desc)

    # 3. Windows 10/11 MS Pinyin (.dat)
    ms_dir = out_dir / "mspinyin"
    ms_name = f"{prefix}_top20k_chs.dat" if len(all_chs) > 20000 else f"{prefix}_chs.dat"
    stats["mspinyin"] = (ms_name, export_mspinyin_dat(all_chs, ms_dir / ms_name, max_entries=20000))

    # 4. Gboard (.zip)
    gb_dir = out_dir / "gboard"
    if len(all_chs) > 30000:
        stats["gboard_top30k"] = export_gboard_zip(all_chs, gb_dir / f"{prefix}_gboard_top30k_chs.zip", "zh-CN", 30000)
        stats["gboard_full"] = export_gboard_zip(all_chs, gb_dir / f"{prefix}_gboard_full_chs.zip", "zh-CN", None)
    else:
        stats["gboard"] = export_gboard_zip(all_chs, gb_dir / f"{prefix}_gboard_chs.zip", "zh-CN", None)

    # 5. macOS / iOS (.plist) + Sogou/QQ/Baidu (.zip) + Universal TSV (.zip)
    oth_dir = out_dir / "others"
    mac_name = f"{prefix}_macos_top5k_chs.plist" if len(all_chs) > 5000 else f"{prefix}_macos_chs.plist"
    stats["macos"] = (mac_name, export_macos_plist(all_chs, oth_dir / mac_name, max_entries=5000))
    stats["sogou_qq_baidu"] = export_sogou_qq_baidu_zip(all_chs, oth_dir / f"{prefix}_sogou_qq_baidu_chs.zip", prefix)
    stats["universal_tsv"] = export_universal_tsv_zip(cat_chs, cat_cht, oth_dir / f"{prefix}_universal_tsv.zip", prefix)

    # Per-category summary
    stats["by_category_chs"] = {k: len(v) for k, v in cat_chs.items()}
    stats["by_category_cht"] = {k: len(v) for k, v in cat_cht.items()}
    return stats
