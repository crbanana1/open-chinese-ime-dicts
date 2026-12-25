# 07 · 清华开放中文词库 THUOCL（11 行业全平台专业词库）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data Source](https://img.shields.io/badge/Data-MIT-green.svg)](#数据来源与许可)
[![Entries](https://img.shields.io/badge/词条数-150%2C451%20(简)-brightgreen)](#一键直接下载)

基于清华大学自然语言处理实验室开源的 **[thunlp/THUOCL](https://github.com/thunlp/THUOCL)**（MIT 协议，带真实文档词频 DF），覆盖 **IT（12,853）、动物（17,159）、财经（3,799）、汽车（1,750）、成语（8,519）、地名（44,762）、饮食（8,966）、法律（7,522）、历史名人（13,654）、医学（18,733）、诗词（13,618）** 共 11 个专业领域。

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`thuocl_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/fcitx5/thuocl_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/fcitx5/thuocl_chs.txt) | 简体 | 150,451 | 3.0 MB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`thuocl_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/fcitx5/thuocl_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/fcitx5/thuocl_cht.txt) | 繁体 | 150,450 | 3.0 MB | 繁体版二进制与纯文本词库 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`thuocl_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/rime/thuocl_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/rime/thuocl_cht.dict.yaml) | 简/繁 | 150,451 | 4.9 MB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`thuocl_top20k_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/mspinyin/thuocl_top20k_chs.dat) | 简体 | 20,000 | 1.1 MB | 原生二进制 `.dat`，系统设置直接导入 |
| **Gboard（安卓谷歌键盘）** | [**`thuocl_gboard_top30k_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/gboard/thuocl_gboard_top30k_chs.zip) / [完整版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/gboard/thuocl_gboard_full_chs.zip) | 简体 | 30,000 | 384 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`thuocl_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/others/thuocl_macos_top5k_chs.plist) | 简体 | 5,000 | 578 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`thuocl_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/others/thuocl_sogou_qq_baidu_chs.zip) | 简体 | 150,451 | 6.4 MB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`thuocl_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/others/thuocl_universal_tsv.zip) | 简+繁 | 150,451 | 4.7 MB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |
| **11 行业独立分包（Fcitx5 + Rime）** | [**`thuocl_by_domain_fcitx5_rime.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/others/thuocl_by_domain_fcitx5_rime.zip) | 简体 | 11 行业 | 5.1 MB | 按 IT/财经/医学/法律/成语/饮食等拆开的独立词库 |

---

## 清洗与校音亮点

- **全量合集 + 11 行业独立分包**：除全量合集外，额外提供 [`thuocl_by_domain_fcitx5_rime.zip`](./others/thuocl_by_domain_fcitx5_rime.zip)，内含 11 个行业各自独立的 Fcitx5 `.dict` 与 Rime `.dict.yaml`，可按需单选 IT/财经/医学/成语等；
- **真实语料词频权重 + 行业多音校音**：保留清华语料 DF 词频对数加权，并校正 `银行 (yin'hang)`、`会计 (kuai'ji)`、`调试 (tiao'shi)`、`调度 (diao'du)`、`校验 (jiao'yan)`、`重载 (chong'zai)`、`重构 (chong'gou)`、`没收 (mo'shou)`、`供给 (gong'ji)` 等行业词读音。

---

## 数据来源与许可

- **原始数据**：[thunlp/THUOCL](https://github.com/thunlp/THUOCL)（MIT License，清华大学自然语言处理与社会人文计算实验室）。
- **构建代码与文档**：[`builders/build_07_thuocl.py`](../../builders/build_07_thuocl.py) 及公共引擎遵循 **[MITNC-1.1](../../LICENSE)**。
