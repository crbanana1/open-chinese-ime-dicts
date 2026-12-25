# 08 · 中国现行行政区划词库（省 · 市 · 区县 · 乡镇街道 · 港澳台）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-MIT-green.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-65%2C095%20(简)-brightgreen)](#一键直接下载)

基于 **[modood/Administrative-divisions-of-China](https://github.com/modood/Administrative-divisions-of-China)**（MIT 协议）构建，完整收录全国 **省/直辖市/自治区（62）、地级市/自治州/盟（666）、区县/县级市（5,729）、全国乡镇与街道（59,490）及港澳台地区（756）**（已剔除「市辖区」「办事处」等冗余后缀与数十万条「XX村委会」干扰项）。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`china_divisions_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/fcitx5/china_divisions_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/fcitx5/china_divisions_chs.txt) | 简体 | 65,095 | 1.1 MB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`china_divisions_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/fcitx5/china_divisions_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/fcitx5/china_divisions_cht.txt) | 繁体 | 65,095 | 1.1 MB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`china_divisions_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/rime/china_divisions_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/rime/china_divisions_cht.dict.yaml) | 简/繁 | 65,095 | 1.8 MB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`china_divisions_top20k_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/mspinyin/china_divisions_top20k_chs.dat) | 简体 | 20,000 | 1.1 MB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`china_divisions_gboard_top30k_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/gboard/china_divisions_gboard_top30k_chs.zip) / [完整版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/gboard/china_divisions_gboard_full_chs.zip) | 简体 | 30,000 | 248 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`china_divisions_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/others/china_divisions_macos_top5k_chs.plist) | 简体 | 5,000 | 580 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`china_divisions_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/others/china_divisions_sogou_qq_baidu_chs.zip) | 简体 | 65,095 | 1.5 MB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`china_divisions_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/others/china_divisions_universal_tsv.zip) | 简+繁 | 65,095 | 1.0 MB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 清洗与校音亮点

- **全国多音地名全校音（21/21 实测全通过）**：`六安 (lu'an)`、`歙县 (she'xian)`、`番禺 (pan'yu)`、`洪洞 (hong'tong)`、`铅山 (yan'shan)`、`临朐 (lin'qu)`、`邛崃 (qiong'lai)`、`盱眙 (xu'yi)`、`乐清 (yue'qing)`、`乐亭 (lao'ting)`、`大城 (dai'cheng)`、`繁峙 (fan'shi)`、`荥阳 (xing'yang)`、`荥经 (ying'jing)`、`渑池 (mian'chi)`、`犍为 (qian'wei)`、`什邡 (shi'fang)`、`蚌埠 (beng'bu)`、`百色 (bai'se)`、`中牟 (zhong'mu)`；
- **行政层级分级加权**：省 > 市 > 区县/港澳台 > 乡镇街道，填地址、写公文与地理物流工作一气呵成。

---

## 数据来源与许可

- **原始数据**：[modood/Administrative-divisions-of-China](https://github.com/modood/Administrative-divisions-of-China)（MIT License）。
- **构建代码与文档**：[`builders/build_08_china_divisions.py`](../../builders/build_08_china_divisions.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
