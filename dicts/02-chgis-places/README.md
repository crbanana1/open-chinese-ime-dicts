# 02 · CHGIS 中国历代历史古地名词库（公元前 763 年—1911 年）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-CHGIS%20v6%20%2F%20TGAZ-blue.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-54%2C918%20(简)-brightgreen)](#一键直接下载)

基于哈佛大学与复旦大学联合维护的 **CHGIS v6 / TGAZ（Temporal Gazetteer）** 历史地理数据库（经 [`kltng/tgaz-sqlite`](https://github.com/kltng/tgaz-sqlite) 整理），覆盖公元前 763 年至 1911 年的历代政区（行省、道、路、府、郡、州、县、卫、国）与历史古地名/聚落/名关。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`chgis_places_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/fcitx5/chgis_places_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/fcitx5/chgis_places_chs.txt) | 简体 | 54,918 | 885 KB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`chgis_places_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/fcitx5/chgis_places_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/fcitx5/chgis_places_cht.txt) | 繁体 | 55,434 | 902 KB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`chgis_places_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/rime/chgis_places_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/rime/chgis_places_cht.dict.yaml) | 简/繁 | 54,918 | 1.3 MB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`chgis_places_top20k_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/mspinyin/chgis_places_top20k_chs.dat) | 简体 | 20,000 | 1015 KB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`chgis_places_gboard_top30k_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/gboard/chgis_places_gboard_top30k_chs.zip) / [完整版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/gboard/chgis_places_gboard_full_chs.zip) | 简体 | 30,000 | 261 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`chgis_places_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/others/chgis_places_macos_top5k_chs.plist) | 简体 | 5,000 | 567 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`chgis_places_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/others/chgis_places_sogou_qq_baidu_chs.zip) | 简体 | 54,918 | 1.5 MB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`chgis_places_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/others/chgis_places_universal_tsv.zip) | 简+繁 | 54,918 | 1.0 MB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 清洗与校音亮点

- **政区层级与存续时长加权**：结合上下级政区隶属（`part_of`）、沿革关系（`prec_by`）与存续年份自动加权，长安、洛阳、会稽郡、应天府等名城稳居前列；
- **历代古地名异读专项校音**：内置 100+ 历史多音地名规则，涵盖 `会稽 (kuai'ji)`、`番禺 (pan'yu)`、`歙县 (she'xian)`、`六安 (lu'an)`、`单县 (shan'xian)`、`洪洞 (hong'tong)`、`铅山 (yan'shan)`、`并州 (bing'zhou)`、`荥阳 (xing'yang)`、`渑池 (mian'chi)`、`犍为 (qian'wei)`、`龟兹 (qiu'ci)`、`吐蕃 (tu'bo)`、`大宛 (da'yuan)` 等。

---

## 数据来源与许可

- **原始数据**：CHGIS, Version 6 © Fairbank Center for Chinese Studies of Harvard University and Center for Historical Geographical Studies at Fudan University（非商业学术使用，详见 [CHGIS 官方说明](https://chgis.hudci.org/) 与 [`kltng/tgaz-sqlite`](https://github.com/kltng/tgaz-sqlite)）。
- **构建代码与文档**：[`builders/build_02_chgis_places.py`](../../builders/build_02_chgis_places.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
