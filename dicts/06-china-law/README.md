# 06 · 中国现行法律法规、刑法罪名与法学术语词库

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-PRC%20Laws%20%2B%20MIT-blue.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-12%2C072%20(简)-brightgreen)](#一键直接下载)

整合 **[LawRefBook/Laws](https://github.com/LawRefBook/Laws)**（国家法律法规数据库）、**[ImCa0/just-laws](https://github.com/ImCa0/just-laws)**（《刑法》全量罪名库）与 **[thunlp/THUOCL](https://github.com/thunlp/THUOCL)** 法律子库，收录 **3,495 条现行法律/法规/司法解释名称（含简称与全称）**、**718 条刑法罪名**及 **8,441 条高频法学专业术语**。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`china_law_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/fcitx5/china_law_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/fcitx5/china_law_chs.txt) | 简体 | 12,072 | 326 KB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`china_law_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/fcitx5/china_law_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/fcitx5/china_law_cht.txt) | 繁体 | 12,072 | 326 KB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`china_law_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/rime/china_law_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/rime/china_law_cht.dict.yaml) | 简/繁 | 12,072 | 710 KB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`china_law_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/mspinyin/china_law_chs.dat) | 简体 | 12,072 | 522 KB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`china_law_gboard_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/gboard/china_law_gboard_chs.zip) | 简体 | 12,072 | 215 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`china_law_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/others/china_law_macos_top5k_chs.plist) | 简体 | 5,000 | 758 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`china_law_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/others/china_law_sogou_qq_baidu_chs.zip) | 简体 | 12,072 | 690 KB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`china_law_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/others/china_law_universal_tsv.zip) | 简+繁 | 12,072 | 470 KB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 清洗与校音亮点

- **法律专有异读校音**：`没收/没收财产 (mo'shou)`、`调解/调解书 (tiao'jie)`、`重婚罪 (chong'hun'zui)`、`发回重审 (fa'hui'chong'shen)`、`数罪并罚 (shu'zui'bing'fa)`、`假释 (jia'shi)`、`弹劾 (tan'he)`、`给付 (ji'fu)`、`逮捕 (dai'bu)`、`供述 (gong'shu)`；
- **精炼高效**：仅 1.2 万词条，几乎不占内存、不干扰日常打字，法学生与法律从业者文书写作利器。

---

## 数据来源与许可

- **原始数据**：[LawRefBook/Laws](https://github.com/LawRefBook/Laws) + [ImCa0/just-laws](https://github.com/ImCa0/just-laws) + [thunlp/THUOCL](https://github.com/thunlp/THUOCL)（MIT）。
- **构建代码与文档**：[`builders/build_06_china_law.py`](../../builders/build_06_china_law.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
