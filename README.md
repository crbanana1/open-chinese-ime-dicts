# 开源中文专业领域全平台输入法词库合集（Open Chinese IME Dicts）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](./LICENSE)
[![Dictionaries](https://img.shields.io/badge/已上线词库-10%20套%20(%2B%20CBDB%20共%2011%20套)-brightgreen)](#词库目录与一键下载)
[![Platforms](https://img.shields.io/badge/全平台支持-Fcitx5%20%7C%20Rime%20%7C%20微软拼音%20%7C%20Gboard%20%7C%20macOS%20%7C%20搜狗%2FQQ%2F百度-orange)](#词库目录与一键下载)

收集高质量开源学术与专业数据集，经过**数据清洗、多音字与领域异读校音、热度权重校准、简繁转换与防乱码处理**，统一编译为全平台主流输入法开箱即用的拼音/双拼词库（均支持 **Fcitx5/安卓小企鹅、Rime/雾凇拼音、Windows 微软拼音、Gboard、macOS/iOS、搜狗/QQ/百度及通用 TSV**）。

---

## 词库目录与一键下载

> 每套词库点击名称即可查看全格式详情页与专项校音说明；常用输入法可直接点表内快捷链接**免登录一键下载**。

| 编号 | 词库名称（点击看全格式与说明） | 数据来源 | 状态 | 词条规模（简） | 快捷下载（Fcitx5 / Rime / 微软 / Gboard） |
| :---: | --- | --- | :---: | ---: | --- |
| **00** | **[CBDB 历代人物与文史专名](https://github.com/crbanana1/cbdb-ime-dict)**（独立姊妹仓库） | 哈佛/北大/中研院 CBDB | ✅ 已发布 | 261,560 | [Fcitx5](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/cbdb_chs.dict) · [Rime](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/rime/cbdb_chs.dict.yaml) · [微软](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/mspinyin/cbdb_mspinyin_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/gboard/cbdb_gboard_top30k_chs.zip) |
| **01** | **[DILA 佛学规范资料库](./dicts/01-dila-buddhist/README.md)**（高僧·寺院·大藏经） | 法鼓文理学院 DILA | ✅ 已发布 | 133,752 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/rime/dila_buddhist_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/mspinyin/dila_buddhist_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/gboard/dila_buddhist_gboard_top30k_chs.zip) |
| **02** | **[CHGIS 中国历代历史古地名](./dicts/02-chgis-places/README.md)**（763 BCE–1911） | 哈佛 & 复旦 CHGIS v6 | ✅ 已发布 | 54,918 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/fcitx5/chgis_places_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/rime/chgis_places_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/mspinyin/chgis_places_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/02-chgis-places/gboard/chgis_places_gboard_top30k_chs.zip) |
| **03** | **[中华古代诗词曲赋](./dicts/03-chinese-poetry/README.md)**（先秦至清代全朝代精选日常版） | chinese-poetry + 公版古籍 | ✅ 已发布 | 338,824 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/03-chinese-poetry/fcitx5/chinese_poetry_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/03-chinese-poetry/rime/chinese_poetry_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/03-chinese-poetry/mspinyin/chinese_poetry_top20k_chs.dat) · [按文体 5 分包](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/03-chinese-poetry/others/chinese_poetry_by_genre_fcitx5_rime.zip) |
| **04** | **[《中国植物志》植物物种名录](./dicts/04-china-flora/README.md)**（科·属·种） | plantlist_data / 植物志 | ✅ 已发布 | 53,442 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/fcitx5/china_flora_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/rime/china_flora_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/mspinyin/china_flora_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/04-china-flora/gboard/china_flora_gboard_top30k_chs.zip) |
| **05** | **[中医药全库](./dicts/05-tcm-medicine/README.md)**（药材·方剂·WHO 361 穴位·经络） | tcm-db + Acu361 | ✅ 已发布 | 2,789 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/fcitx5/tcm_medicine_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/rime/tcm_medicine_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/mspinyin/tcm_medicine_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/05-tcm-medicine/gboard/tcm_medicine_gboard_chs.zip) |
| **06** | **[中国现行法律法规与刑法罪名](./dicts/06-china-law/README.md)**（法条·罪名·术语） | LawRefBook + just-laws | ✅ 已发布 | 12,072 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/fcitx5/china_law_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/rime/china_law_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/mspinyin/china_law_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/06-china-law/gboard/china_law_gboard_chs.zip) |
| **07** | **[清华 THUOCL 11 行业专业词库](./dicts/07-thuocl/README.md)**（合集 + 11 分包） | thunlp/THUOCL (MIT) | ✅ 已发布 | 150,451 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/fcitx5/thuocl_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/rime/thuocl_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/mspinyin/thuocl_top20k_chs.dat) · [11 行业分包](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/07-thuocl/others/thuocl_by_domain_fcitx5_rime.zip) |
| **08** | **[中国现行行政区划](./dicts/08-china-divisions/README.md)**（省市区县乡镇街道+港澳台） | Administrative-divisions (MIT) | ✅ 已发布 | 65,095 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/fcitx5/china_divisions_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/rime/china_divisions_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/mspinyin/china_divisions_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/08-china-divisions/gboard/china_divisions_gboard_top30k_chs.zip) |
| **09** | **[历代「全某朝某体」无删减分卷大词库](./dicts/09-classical-unabridged/README.md)**（全唐诗/全宋诗/全宋词/全元曲/历代辞赋等 10 卷） | chinese-poetry + 公版古籍 | ✅ 已发布 | 3,896,544 (10 卷) | [查看全 10 卷目录](./dicts/09-classical-unabridged/README.md) · [全唐诗](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/09-classical-unabridged/fcitx5/02_quantangshi_chs.dict) · [全宋词](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/09-classical-unabridged/fcitx5/05_quansongci_chs.dict) · [全元曲](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/09-classical-unabridged/fcitx5/07_quanyuanqu_chs.dict) · [历代辞赋](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/09-classical-unabridged/fcitx5/09_lidai_cifu_chs.dict) |
| **10** | **[诸子百家与先秦经子词库](./dicts/10-zhuzi-classics/README.md)**（儒/道/法/墨/兵/杂/名纵横/农 45 部典籍） | Classical-Modern (MIT) + 公版古籍 | ✅ 已发布 | 255,472 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/10-zhuzi-classics/fcitx5/zhuzi_classics_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/10-zhuzi-classics/rime/zhuzi_classics_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/10-zhuzi-classics/mspinyin/zhuzi_classics_top20k_chs.dat) · [按流派 8 分包](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/10-zhuzi-classics/others/zhuzi_classics_by_school_fcitx5_rime.zip) |

---

## 各平台通用导入方法

- **安卓版小企鹅输入法 5（Fcitx5 for Android）**：下载对应 `*_chs.dict` → 打开小企鹅输入法 5 → **附加组件 → 拼音（齿轮）→ 词典 → 右下角 + 号**导入并启用（或直接在文件管理器点击 `.dict` 用小企鹅打开）。
- **桌面端 Fcitx5**：将 `*_chs.dict` 放入 `~/.local/share/fcitx5/pinyin/dictionaries/`（Linux）或 `~/Library/fcitx5/pinyin/dictionaries/`（macOS）后重启。
- **Rime（雾凇拼音 `rime-ice` / 朙月拼音 / 小狼毫 / 鼠须管 / 同文 / 仓输入法）**：将 `*_chs.dict.yaml` 放入用户配置目录，在主词典的 `import_tables:` 下加入该词典名后**重新部署**。
- **Windows 10/11 微软拼音**：**设置 → 时间和语言 → 语言 → 中文选项 → 微软拼音 → 词库和自学习 → 添加或编辑自定义短语 → 导入** `.dat` 文件。
- **Gboard（安卓谷歌键盘）**：**Gboard 设置 → 字典 → 个人字典 → 中文（简体）→ 右上角 ⋮ → 导入** `.zip` 文件（无需解压）。
- **macOS / iOS 系统自带拼音**：在 Mac 上打开 **系统设置 → 键盘 → 文本替换**，拖入 `.plist` 文件，自动经 iCloud 同步到 iPhone/iPad。
- **搜狗 / QQ / 百度 / 微信 / 讯飞等**：使用各词库 `others/` 下的对应文本包，或用 [深蓝词库转换（imewlconverter）](https://github.com/studyzy/imewlconverter) 将 `*_universal_tsv.zip` 转为 50+ 种任意格式。

---

## 仓库结构与许可

```text
open-chinese-ime-dicts/
├── common/          # 公共多音字校音、OpenCC 保护与全平台多输入法导出引擎
├── builders/        # 8 个数据源的独立构建脚本（可一键复现与更新）
└── dicts/           # 8 套预编译的全平台词库成品与分库文档
```

- **本仓库原创代码、校音规则、编排逻辑与文档**：采用 **[MIT + No Capture License (MITNC-1.1)](./LICENSE)**（`SPDX-License-Identifier: LicenseRef-MITNC-1.1`），对普通用户、个人开发者与科研团队完全免费开放，保留文本与数据挖掘权利并排除受限 AI 实体抓取训练。
- **各子词库底层数据**：遵循对应上游开源数据集的原始许可协议（详见每个子目录下的 `README.md`）。
