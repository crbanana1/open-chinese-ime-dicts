# 04 · 《中国植物志》植物物种名录词库（科 · 属 · 种）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-Flora%20of%20China-green.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-53%2C442%20(简)-brightgreen)](#一键直接下载)

基于 **[helixcn/plantlist_data](https://github.com/helixcn/plantlist_data)**（参考《中国植物志》、CVH 中国数字植物标本馆与《中国生物多样性红色名录》）构建，收录 **724 个植物科名**、**7,453 个属名**与 **45,486 个中国植物中文物种名**，按省级分布广度与分类层级加权。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`china_flora_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/fcitx5/china_flora_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/fcitx5/china_flora_chs.txt) | 简体 | 53,442 | 889 KB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`china_flora_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/fcitx5/china_flora_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/fcitx5/china_flora_cht.txt) | 繁体 | 53,442 | 890 KB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`china_flora_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/rime/china_flora_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/rime/china_flora_cht.dict.yaml) | 简/繁 | 53,442 | 1.8 MB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`china_flora_top20k_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/mspinyin/china_flora_top20k_chs.dat) | 简体 | 20,000 | 1.2 MB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`china_flora_gboard_top30k_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/gboard/china_flora_gboard_top30k_chs.zip) / [完整版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/gboard/china_flora_gboard_full_chs.zip) | 简体 | 30,000 | 323 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`china_flora_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/others/china_flora_macos_top5k_chs.plist) | 简体 | 5,000 | 591 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`china_flora_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/others/china_flora_sogou_qq_baidu_chs.zip) | 简体 | 53,442 | 1.8 MB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`china_flora_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/others/china_flora_universal_tsv.zip) | 简+繁 | 53,442 | 1.2 MB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 清洗与校音亮点

- **植物学异读字校音**：修正 `酢浆草 (cu'jiang'cao)`、`紫菀 (zi'wan)`、`桔梗 (jie'geng)`、`薄荷 (bo'he)`、`白术/苍术 (zhu)`、`茜草 (qian'cao)`、`荨麻 (qian'ma)`、`芫荽 (yan'sui)`、`芫花 (yuan'hua)`、`荸荠 (bi'qi)`、`重楼 (chong'lou)`、`侧柏/卷柏 (bai)`、`蓼 (liao)`、`栎 (li)`、`槭 (qi)`、`葎草 (lv'cao)`、`葶苈 (ting'li)` 等；
- **自然博物与科研刚需**：覆盖苔藓、蕨类、裸子植物与被子植物，生僻草字头/木字旁植物名一次打出。

---

## 数据来源与许可

- **原始数据**：[helixcn/plantlist_data](https://github.com/helixcn/plantlist_data)（参考《中国植物志》等公开学术名录，学术引用请注明原数据来源）。
- **构建代码与文档**：[`builders/build_04_china_flora.py`](../../builders/build_04_china_flora.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
