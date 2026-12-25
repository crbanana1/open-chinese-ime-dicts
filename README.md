# 开源中文专业领域全平台输入法词库合集（Open Chinese IME Dicts）

[![License: MITNC-1.1](https://img.shields.io/badge/Code%20License-MITNC--1.1-red.svg)](./LICENSE)
[![Platforms](https://img.shields.io/badge/全平台支持-Fcitx5%20%7C%20Rime%20%7C%20微软拼音%20%7C%20Gboard%20%7C%20macOS%20%7C%20搜狗%2FQQ%2F百度-orange)](#词库目录与一键下载)

收集高质量开源学术与专业数据集，经过**数据清洗、多音字与领域异读校音、热度权重校准、简繁转换与防乱码处理**，统一编译为全平台主流输入法开箱即用的拼音/双拼词库（均支持 **Fcitx5/安卓小企鹅、Rime/雾凇拼音、Windows 微软拼音、Gboard、macOS/iOS、搜狗/QQ/百度及通用 TSV**）。

---

## 词库目录与一键下载

> 每套词库点击「详情与全格式」即可查看该库全部平台直链；常用输入法可直接点表内快捷链接下载（免登录）。

| 编号 | 词库名称 | 数据来源 | 状态 | 词条规模（简） | 快捷下载（Fcitx5 / Rime / 微软 / Gboard） |
| :---: | --- | --- | :---: | ---: | --- |
| **00** | **[CBDB 历代人物与文史专名](https://github.com/crbanana1/cbdb-ime-dict)**（独立姊妹仓库） | 哈佛/北大/中研院 CBDB | ✅ 已发布 | 261,560 | [Fcitx5](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/cbdb_chs.dict) · [Rime](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/rime/cbdb_chs.dict.yaml) · [微软](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/mspinyin/cbdb_mspinyin_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/cbdb-ime-dict/raw/main/dicts/gboard/cbdb_gboard_top30k_chs.zip) |
| **01** | **[DILA 佛学规范资料库](./dicts/01-dila-buddhist/README.md)**（高僧·寺院·大藏经） | 法鼓文理学院 DILA | ✅ 已发布 | 133,752 | [Fcitx5](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/fcitx5/dila_buddhist_chs.dict) · [Rime](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/rime/dila_buddhist_chs.dict.yaml) · [微软](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/mspinyin/dila_buddhist_top20k_chs.dat) · [Gboard](https://github.com/crbanana1/open-chinese-ime-dicts/raw/main/dicts/01-dila-buddhist/gboard/dila_buddhist_gboard_top30k_chs.zip) |
| **02** | CHGIS 中国历代历史古地名 | 哈佛 & 复旦 CHGIS | 🚧 规划中 | — | 即将上线 |
| **03** | 中华古诗词（词牌·曲牌·名句·意象） | chinese-poetry | 🚧 规划中 | — | 即将上线 |
| **04** | 《中国植物志》植物物种名录 | plantlist_data / CoL | 🚧 规划中 | — | 即将上线 |
| **05** | 中医药全库（药材·方剂·穴位·证候） | 开源中医药数据库 | 🚧 规划中 | — | 即将上线 |
| **06** | 中国现行法律法规与刑法罪名 | LawRefBook / 公开法规 | 🚧 规划中 | — | 即将上线 |
| **07** | 清华 THUOCL 11 行业专业词库 | thunlp/THUOCL (MIT) | 🚧 规划中 | — | 即将上线 |
| **08** | 中国现行五级行政区划（含多音地名校音） | 行政区划公开库 | 🚧 规划中 | — | 即将上线 |

---

## 各平台通用导入方法

- **安卓版小企鹅输入法 5（Fcitx5 for Android）**：下载对应 `*_chs.dict` → 打开小企鹅输入法 5 → **附加组件 → 拼音（齿轮）→ 词典 → 右下角 + 号**导入并启用（或直接在文件管理器点击 `.dict` 用小企鹅打开）。
- **桌面端 Fcitx5**：将 `*_chs.dict` 放入 `~/.local/share/fcitx5/pinyin/dictionaries/`（Linux）或 `~/Library/fcitx5/pinyin/dictionaries/`（macOS）后重启。
- **Rime（雾凇拼音 `rime-ice` / 朙月拼音 / 小狼毫 / 鼠须管 / 同文 / 仓输入法）**：将 `*_chs.dict.yaml` 放入用户配置目录，在主词典的 `import_tables:` 下加入该词典名后**重新部署**。
- **Windows 10/11 微软拼音**：**设置 → 时间和语言 → 语言 → 中文选项 → 微软拼音 → 词库和自学习 → 添加或编辑自定义短语 → 导入** `.dat` 文件。
- **Gboard（安卓谷歌键盘）**：**Gboard 设置 → 字典 → 个人字典 → 中文（简体）→ 右上角 ⋮ → 导入** `.zip` 文件（无需解压）。
- **macOS / iOS 系统自带拼音**：在 Mac 上打开 **系统设置 → 键盘 → 文本替换**，拖入 `.plist` 文件，自动经 iCloud 同步到 iPhone/iPad。
- **搜狗 / QQ / 百度 / 微信 / 讯飞等**：使用 `others/` 下的对应文本包，或用 [深蓝词库转换（imewlconverter）](https://github.com/studyzy/imewlconverter) 将 `*_universal_tsv.zip` 转为 50+ 种任意格式。

---

## 仓库结构与许可

```text
open-chinese-ime-dicts/
├── common/          # 公共多音字校音、OpenCC 保护与全平台多输入法导出引擎
├── builders/        # 各数据源独立构建脚本（可一键复现与更新）
└── dicts/           # 预编译的各领域全平台词库成品
```

- **本仓库原创代码、校音规则、编排逻辑与文档**：采用 **[MIT + No Capture License (MITNC-1.1)](./LICENSE)**（`SPDX-License-Identifier: LicenseRef-MITNC-1.1`），对普通用户、个人开发者与科研团队完全免费开放，保留文本与数据挖掘权利并排除受限 AI 实体抓取训练。
- **各子词库底层数据**：遵循对应上游开源数据集的原始许可协议（详见每个子目录下的 `README.md`）。
