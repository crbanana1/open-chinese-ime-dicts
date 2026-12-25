# 05 · 中医药全库词库（中药材 · 经典方剂 · WHO 361 穴位 · 经络病证）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-TCM%20%2B%20WHO%20361-teal.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-2%2C789%20(简)-brightgreen)](#一键直接下载)

整合 **[xiaogege6697/tcm-db](https://github.com/xiaogege6697/tcm-db)** 与 **[Elwyn921/Acu361](https://github.com/Elwyn921/Acu361)**（WHO 361 标准经络穴位数据集）及中国药典核心药材/经方，精炼收录 **631 味中药与别名、358 首经典方剂、734 条标准穴位（含「X穴」后缀）、15 条经脉、894 条病证与治法、54 部中医典籍**。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`tcm_medicine_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/fcitx5/tcm_medicine_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/fcitx5/tcm_medicine_chs.txt) | 简体 | 2,789 | 55 KB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`tcm_medicine_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/fcitx5/tcm_medicine_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/fcitx5/tcm_medicine_cht.txt) | 繁体 | 2,788 | 55 KB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`tcm_medicine_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/rime/tcm_medicine_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/rime/tcm_medicine_cht.dict.yaml) | 简/繁 | 2,789 | 79 KB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`tcm_medicine_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/mspinyin/tcm_medicine_chs.dat) | 简体 | 2,789 | 150 KB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`tcm_medicine_gboard_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/gboard/tcm_medicine_gboard_chs.zip) | 简体 | 2,789 | 29 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`tcm_medicine_macos_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/others/tcm_medicine_macos_chs.plist) | 简体 | 2,789 | 321 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`tcm_medicine_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/others/tcm_medicine_sogou_qq_baidu_chs.zip) | 简体 | 2,789 | 89 KB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`tcm_medicine_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/others/tcm_medicine_universal_tsv.zip) | 简+繁 | 2,789 | 62 KB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 清洗与校音亮点

- **中医药专用异读全校音**：`白术/苍术/莪术 (zhu)`、`阿胶 (e'jiao / a'jiao)`、`黄柏 (huang'bo / huang'bai)`、`枳壳 (zhi'qiao / zhi'ke)`、`桔梗 (jie'geng)`、`薄荷 (bo'he)`、`茜草 (qian'cao)`、`诃子 (he'zi)`、`紫菀 (zi'wan)`、`葶苈子 (ting'li'zi)`；
- **针灸穴位专业读音**：全部背俞穴（`肾俞`、`肺俞`、`心俞`、`肝俞`、`脾俞`、`胃俞`等）统一校正为 **`shu`**（而非 `yu`），并校对 `膻中 (dan'zhong / shan'zhong)`、`攒竹 (cuan'zhu)`、`率谷 (shuai'gu)`、`颊车 (jia'che)`、`曲池 (qu'chi)` 等。

---

## 数据来源与许可

- **原始数据**：[xiaogege6697/tcm-db](https://github.com/xiaogege6697/tcm-db) + [Elwyn921/Acu361](https://github.com/Elwyn921/Acu361)（WHO 标准穴位）。
- **构建代码与文档**：[`builders/build_05_tcm_medicine.py`](../../builders/build_05_tcm_medicine.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
