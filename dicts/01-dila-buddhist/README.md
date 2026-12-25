# 01 · DILA 佛学规范资料库词库（历代高僧 · 寺院圣地 · 大藏经书目）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](../../LICENSE)
[![Data: CC BY-SA 3.0](https://img.shields.io/badge/Data%20License-CC%20BY--SA%203.0-blue.svg)](https://creativecommons.org/licenses/by-sa/3.0/)
[![Entries](https://img.shields.io/badge/词条数-133%2C752%20(简)%20%2F%20134%2C674%20(繁)-brightgreen)](#一键直接下载)

基于 **法鼓文理学院（DILA）佛学规范资料库**（[`DILA-edu/Authority-Databases`](https://github.com/DILA-edu/Authority-Databases)，数据截至 `2026-12-01`）构建的全平台多输入法词库，收录：
- **历代高僧、译经师、菩萨名号与法号/赐号**：84,235 条（简）/ 84,695 条（繁）
- **佛学古地名、寺院、名山、石窟与西域/古印度佛国**：45,517 条（简）/ 45,959 条（繁）
- **大藏经（大正藏、卍续藏、嘉兴藏、房山石经等）经论书目**：4,882 条（简）/ 4,891 条（繁）

---

## 一键直接下载（免登录）

| 适用输入法 | 文件（点击直接下载） | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| **Fcitx5 / 安卓小企鹅** | [**`dila_buddhist_chs.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_chs.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_chs.txt) | 简体 | 133,752 | 2.3 MB | **推荐首选**：小企鹅/桌面 Fcitx5 直接导入 |
| **Fcitx5 / 安卓小企鹅（繁）** | [**`dila_buddhist_cht.dict`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_cht.dict) / [文本版 `.txt`](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_cht.txt) | 繁体 | 134,674 | 2.4 MB | 保留法鼓山原始繁体 |
| **Rime（雾凇 / 朙月 / 小狼毫 / 鼠须管 / 同文 / 仓）** | [**`dila_buddhist_chs.dict.yaml`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/rime/dila_buddhist_chs.dict.yaml) / [繁体版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/rime/dila_buddhist_cht.dict.yaml) | 简/繁 | 133,752 | 3.7 MB | 挂载到 `import_tables` 后重新部署 |
| **Windows 10/11 微软拼音** | [**`dila_buddhist_top20k_chs.dat`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/mspinyin/dila_buddhist_top20k_chs.dat) | 简体 | 20,000 | 1.1 MB | 原生二进制，精选 Top 2 万高频佛学专名 |
| **Gboard（安卓谷歌键盘）** | [**`dila_buddhist_gboard_top30k_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/gboard/dila_buddhist_gboard_top30k_chs.zip) / [完整版](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/gboard/dila_buddhist_gboard_full_chs.zip) | 简体 | 30,000 | 306 KB | Gboard 个人字典直接导入（无需解压） |
| **macOS / iOS 原生拼音** | [**`dila_buddhist_macos_top5k_chs.plist`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/others/dila_buddhist_macos_top5k_chs.plist) | 简体 | 5,000 | 582 KB | 拖入 macOS「文本替换」，支持 iCloud 同步 |
| **搜狗 / QQ / 百度拼音** | [**`dila_buddhist_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/others/dila_buddhist_sogou_qq_baidu_chs.zip) | 简体 | 133,752 | 4.1 MB | 含搜狗(GBK)、QQ(UTF-16)、百度(UTF-16) |
| **通用 TSV（深蓝词库转换）** | [**`dila_buddhist_universal_tsv.zip`**](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/others/dila_buddhist_universal_tsv.zip) | 简+繁 | 133,752 | 2.9 MB | UTF-8 含分类列，可转微信/讯飞/手心/五笔等 |

---

## 佛教专有异读校音亮点

针对常规拼音转换库在佛学词汇上的高频误读做了全面修正：
- **佛教核心异读**：`般若 (bo're)`、`南无 (na'mo)`、`伽蓝 (qie'lan)`、`僧伽 (seng'qie)`、`楞伽 (leng'qie)`、`祇树给孤独园 (qi'shu'ji'gu'du'yuan)`、`阿阇梨 (a'she'li)`、`鸠摩罗什 (jiu'mo'luo'shi)`、`乾闼婆 (qian'ta'po)`、`地藏/大藏/三藏 (zang)`、`大乘/小乘 (cheng)`、`摩诃止观 (mo'he'zhi'guan)`、`高僧传 (gao'seng'zhuan)`；
- **系统级字符纠偏**：修复了 `pypinyin` 将 1,090 条含「佛」字佛典误读为 `fu`（如 `大方广佛华严经`）、172 条「伽」误读为 `ga`、45 条「刹」误读为 `sha`、`维摩诘` 误读为 `ji`、`释迦牟尼` 读成 `mu` 的问题；
- **现代/传统双音兼容**：对 `阿弥陀佛`（`a'mi'tuo'fo` / `e'mi'tuo'fo`）、`瑜伽师地论`（`yu'qie` / `yu'jia`）、`大乘起信论`（`da'cheng` / `da'sheng`）提供双拼写支持；
- **生僻字字体防乱码**：保留 `智顗` 等常用 BMP 汉字，防止 OpenCC 将其转为安卓设备易变方块（□）的扩展 C 区生僻字（`𫖮`）。

---

## 数据来源与许可

- **原始数据**：[法鼓文理學院 佛學規範資料庫（DILA Authority Databases）](https://github.com/DILA-edu/Authority-Databases)（http://authority.dila.edu.tw/），原始数据依 **[CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/)** 授权发布。
- **构建代码与文档**：[`builders/build_01_dila_buddhist.py`](../../builders/build_01_dila_buddhist.py) 及本仓库公共模块遵循 **[MITNC-1.1](../../LICENSE)**。
