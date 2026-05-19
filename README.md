<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

<h1 align="center">🧠 MemPilot</h1>

<p align="center">
  <strong>轻量级 AI Agent 记忆智能管理与持久化引擎</strong><br/>
  <em>Lightweight AI Agent Memory Management & Persistence Engine</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Tests-69%20passing-brightgreen.svg" alt="69 Tests Passing"/>
  <img src="https://img.shields.io/badge/Dependencies-Zero-orange.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-blue.svg" alt="v1.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/gitstq/MemPilot">GitHub</a> &nbsp;|&nbsp;
  <a href="https://github.com/gitstq/MemPilot/issues">Issues</a> &nbsp;|&nbsp;
  <a href="#快速开始">快速开始</a>
</p>

---

<a id="简体中文"></a>

# 🎉 项目介绍

**MemPilot** 是一款专为 AI Agent 设计的轻量级记忆管理与持久化引擎。它为零依赖的纯 Python 实现，基于 SQLite 提供可靠的本地存储，内置 TF-IDF 语义搜索引擎，帮助 AI Agent 实现记忆的创建、检索、分类与持久化管理。

无论你是构建智能对话助手、自动化工作流，还是开发需要长期记忆能力的 AI 应用，MemPilot 都能为你提供开箱即用的记忆管理方案。

## ✨ 核心特性

| 特性 | 说明 |
|:---|:---|
| 💾 **多后端存储** | 默认使用 SQLite，支持导出为 JSON / Markdown / CSV 格式 |
| 🗂️ **多会话管理** | 创建、切换、查看、删除多个独立记忆会话 |
| 🔍 **TF-IDF 语义搜索** | 纯 Python 实现的关键词搜索引擎，无需任何外部依赖 |
| 🏷️ **标签与分类** | 灵活的标签系统，支持按标签筛选和归类记忆 |
| ⭐ **重要性评分** | 自动计算 + 手动覆盖，1-10 分智能权重评估 |
| 🔄 **记忆整合** | 自动合并相似记忆，定期清理过期低价值条目 |
| 📊 **TUI 仪表盘** | 终端内可视化面板，内置 3 套 ANSI 配色主题 |
| 📤 **导入导出** | 支持 JSON、Markdown、CSV 三种格式的导入与导出 |
| 📈 **统计分析** | 记忆总量、标签分布、会话活跃度等多维统计 |
| ⚡ **零外部依赖** | 仅依赖 Python 3.8+ 标准库，安装即用 |

## 🏗️ 架构概览

```
┌─────────────────────────────────────────────────────┐
│                     CLI 入口层                       │
│              (argparse 命令行解析)                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ 记忆管理  │  │ 会话管理  │  │   搜索引擎       │  │
│  │ Memory   │  │ Session  │  │   TF-IDF Search  │  │
│  └────┬─────┘  └────┬─────┘  └────────┬─────────┘  │
│       │              │                  │            │
│  ┌────┴──────────────┴──────────────────┴─────────┐  │
│  │              存储层 Storage                     │  │
│  │         (SQLite / JSON / CSV / Markdown)       │  │
│  └────────────────────┬───────────────────────────┘  │
│                       │                              │
├───────────────────────┼──────────────────────────────┤
│  ┌──────────┐  ┌─────┴──────┐  ┌────────────────┐   │
│  │ TUI 主题  │  │  配置管理  │  │  导入/导出     │   │
│  │ Theme    │  │  Config    │  │  Import/Export │   │
│  └──────────┘  └────────────┘  └────────────────┘   │
├─────────────────────────────────────────────────────┤
│                  TUI 仪表盘 Dashboard                 │
│              (ANSI 彩色终端可视化面板)                 │
└─────────────────────────────────────────────────────┘
```

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot

# 安装（开发模式）
pip install -e .

# 或者直接运行，无需安装
python -m mempilot
```

### 五分钟上手

```bash
# 1️⃣ 创建一个会话
mempilot session create "my-project" --description "我的 AI 编程项目"

# 2️⃣ 添加记忆
mempilot add "使用 async/await 处理 I/O 操作" --tags "python,async,最佳实践" --importance 5
mempilot add "数据库架构使用 PostgreSQL 15" --tags "数据库,postgres,架构"

# 3️⃣ 搜索记忆
mempilot search "async python" --limit 5

# 4️⃣ 查看仪表盘
mempilot dashboard

# 5️⃣ 导出记忆
mempilot export --format markdown --output memories.md
```

## 📖 详细使用指南

### 💾 记忆管理

```bash
# 添加一条新记忆
mempilot add "记住审查这个 Pull Request" --tags "工作,审查" --importance 7

# 查看指定记忆的详细信息
mempilot get <id>

# 更新记忆内容、标签或重要性
mempilot update <id> --content "更新后的内容" --tags "新标签1,新标签2"

# 删除记忆（会弹出确认提示）
mempilot delete <id>

# 强制删除，跳过确认
mempilot delete <id> --force
```

### 🗂️ 会话管理

```bash
# 创建新会话
mempilot session create "project-alpha" --description "Alpha 项目记忆"

# 列出所有会话
mempilot session list

# 切换到指定会话
mempilot session switch "project-alpha"

# 查看会话详情
mempilot session info "project-alpha"

# 删除会话
mempilot session delete "project-alpha"
```

### 🔍 搜索与列表

```bash
# 关键词搜索（TF-IDF 语义匹配）
mempilot search "python 异步" --session "my-project" --limit 10

# 列出记忆（支持排序、分页、标签筛选）
mempilot list --session "my-project" --limit 20 --format table
mempilot list --sort importance --order desc --tag "python"
mempilot list --offset 20 --limit 20 --format json
```

### 🏷️ 标签管理

```bash
# 列出所有标签及使用次数
mempilot tag list

# 查看指定标签下的所有记忆
mempilot tag memories "python"
```

### 📤 导入与导出

```bash
# 导出为 JSON
mempilot export --format json --output backup.json

# 导出为 Markdown
mempilot export --format markdown --output memories.md

# 导出为 CSV
mempilot export --format csv --output data.csv

# 仅导出指定会话
mempilot export --format json --session "my-project" --output project.json

# 从 JSON 导入
mempilot import --format json --input backup.json
```

### 🔄 记忆整合

```bash
# 合并相似记忆（相似度阈值 0.8）
mempilot consolidate --threshold 0.8

# 同时清理超过 90 天的低重要性记忆
mempilot consolidate --threshold 0.8 --cleanup-days 90 --cleanup-importance 2
```

### 📊 统计与仪表盘

```bash
# 查看统计概览
mempilot stats

# 打开 TUI 交互式仪表盘
mempilot dashboard

# 自动刷新仪表盘
mempilot dashboard --refresh
```

### ⚙️ 配置管理

```bash
# 查看所有配置项
mempilot config --list

# 获取指定配置
mempilot config --get theme

# 修改配置
mempilot config --set theme ocean

# 重置为默认配置
mempilot config --reset
```

## 💡 设计思路与迭代规划

### 设计理念

MemPilot 的核心设计哲学围绕以下三个原则展开：

- **极简主义**：零外部依赖，仅使用 Python 标准库，降低部署复杂度和安全风险
- **实用至上**：TF-IDF 搜索足以应对大多数关键词匹配场景，避免引入重量级的向量数据库
- **可扩展性**：模块化架构设计，存储层、搜索层、展示层解耦，便于后续扩展

### 技术选型

| 决策点 | 选择 | 理由 |
|:---|:---|:---|
| 存储引擎 | SQLite | 内置于 Python 标准库，无需额外安装，单文件部署 |
| 搜索算法 | TF-IDF | 纯 Python 实现，适合中小规模文本检索 |
| 配置管理 | JSON 文件 | 轻量、可读、易于版本控制 |
| 终端界面 | ANSI 转义码 | 跨平台兼容，无需额外 UI 框架 |

### 迭代规划

- [x] **v1.0.0** — 核心功能：存储、搜索、会话、标签、导入导出、TUI 仪表盘
- [ ] **v1.1.0** — 增强搜索：支持模糊匹配、正则搜索
- [ ] **v1.2.0** — 插件系统：支持自定义存储后端和搜索策略
- [ ] **v2.0.0** — 向量搜索：可选集成 sentence-transformers，提供语义向量检索
- [ ] **v2.1.0** — 远程同步：支持多设备间的记忆数据同步
- [ ] **v3.0.0** — Agent SDK：提供 Python SDK，便于 AI Agent 直接集成调用

## 📦 安装与部署

### 环境要求

- Python 3.8 或更高版本
- pip（Python 包管理器）
- Git（用于克隆仓库）

### 安装方式

```bash
# 方式一：从源码安装（推荐）
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
pip install -e .

# 方式二：直接运行（无需安装）
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
python -m mempilot --help
```

### 运行测试

```bash
# 安装测试依赖
pip install pytest

# 运行全部 69 个单元测试
pytest tests/ -v
```

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！参与贡献的步骤如下：

1. **Fork** 本仓库到你的 GitHub 账号
2. **Clone** 你 Fork 后的仓库到本地
3. 创建功能分支：`git checkout -b feature/your-feature-name`
4. 编写代码并确保通过所有测试：`pytest tests/ -v`
5. 提交代码：`git commit -m "feat: 描述你的改动"`
6. 推送到远程：`git push origin feature/your-feature-name`
7. 提交 **Pull Request**，等待代码审查

### 贡献规范

- 遵循 PEP 8 代码风格
- 为新功能编写对应的单元测试
- 保持零外部依赖的原则
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<a id="繁體中文"></a>

<h1 align="center">🧠 MemPilot</h1>

<p align="center">
  <strong>輕量級 AI Agent 記憶智慧管理與持久化引擎</strong><br/>
  <em>Lightweight AI Agent Memory Management & Persistence Engine</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Tests-69%20passing-brightgreen.svg" alt="69 Tests Passing"/>
  <img src="https://img.shields.io/badge/Dependencies-Zero-orange.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-blue.svg" alt="v1.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/gitstq/MemPilot">GitHub</a> &nbsp;|&nbsp;
  <a href="https://github.com/gitstq/MemPilot/issues">Issues</a> &nbsp;|&nbsp;
  <a href="#快速開始-1">快速開始</a>
</p>

---

# 🎉 專案介紹

**MemPilot** 是一款專為 AI Agent 設計的輕量級記憶管理與持久化引擎。它採用零依賴的純 Python 實現，基於 SQLite 提供可靠的本地儲存，內建 TF-IDF 語義搜尋引擎，協助 AI Agent 實現記憶的建立、檢索、分類與持久化管理。

無論你是建構智慧對話助手、自動化工作流，還是開發需要長期記憶能力的 AI 應用，MemPilot 都能為你提供開箱即用的記憶管理方案。

## ✨ 核心特性

| 特性 | 說明 |
|:---|:---|
| 💾 **多後端儲存** | 預設使用 SQLite，支援匯出為 JSON / Markdown / CSV 格式 |
| 🗂️ **多會話管理** | 建立、切換、檢視、刪除多個獨立記憶會話 |
| 🔍 **TF-IDF 語義搜尋** | 純 Python 實現的關鍵字搜尋引擎，無需任何外部依賴 |
| 🏷️ **標籤與分類** | 靈活的標籤系統，支援按標籤篩選和歸類記憶 |
| ⭐ **重要性評分** | 自動計算 + 手動覆蓋，1-10 分智慧權重評估 |
| 🔄 **記憶整合** | 自動合併相似記憶，定期清理過期低價值條目 |
| 📊 **TUI 儀表盤** | 終端內視覺化面板，內建 3 套 ANSI 配色主題 |
| 📤 **匯入匯出** | 支援 JSON、Markdown、CSV 三種格式的匯入與匯出 |
| 📈 **統計分析** | 記憶總量、標籤分佈、會話活躍度等多維統計 |
| ⚡ **零外部依賴** | 僅依賴 Python 3.8+ 標準庫，安裝即用 |

## 🏗️ 架構概覽

```
┌─────────────────────────────────────────────────────┐
│                     CLI 入口層                       │
│              (argparse 命令列解析)                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ 記憶管理  │  │ 會話管理  │  │   搜尋引擎       │  │
│  │ Memory   │  │ Session  │  │   TF-IDF Search  │  │
│  └────┬─────┘  └────┬─────┘  └────────┬─────────┘  │
│       │              │                  │            │
│  ┌────┴──────────────┴──────────────────┴─────────┐  │
│  │              儲存層 Storage                     │  │
│  │         (SQLite / JSON / CSV / Markdown)       │  │
│  └────────────────────┬───────────────────────────┘  │
│                       │                              │
├───────────────────────┼──────────────────────────────┤
│  ┌──────────┐  ┌─────┴──────┐  ┌────────────────┐   │
│  │ TUI 主題  │  │  設定管理  │  │  匯入/匯出     │   │
│  │ Theme    │  │  Config    │  │  Import/Export │   │
│  └──────────┘  └────────────┘  └────────────────┘   │
├─────────────────────────────────────────────────────┤
│                  TUI 儀表盤 Dashboard                 │
│              (ANSI 彩色終端視覺化面板)                 │
└─────────────────────────────────────────────────────┘
```

## 🚀 快速開始

### 安裝

```bash
# 複製倉庫
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot

# 安裝（開發模式）
pip install -e .

# 或者直接執行，無需安裝
python -m mempilot
```

### 五分鐘上手

```bash
# 1️⃣ 建立一個會話
mempilot session create "my-project" --description "我的 AI 程式設計專案"

# 2️⃣ 新增記憶
mempilot add "使用 async/await 處理 I/O 操作" --tags "python,async,最佳實踐" --importance 5
mempilot add "資料庫架構使用 PostgreSQL 15" --tags "資料庫,postgres,架構"

# 3️⃣ 搜尋記憶
mempilot search "async python" --limit 5

# 4️⃣ 檢視儀表盤
mempilot dashboard

# 5️⃣ 匯出記憶
mempilot export --format markdown --output memories.md
```

## 📖 詳細使用指南

### 💾 記憶管理

```bash
# 新增一條新記憶
mempilot add "記得審查這個 Pull Request" --tags "工作,審查" --importance 7

# 檢視指定記憶的詳細資訊
mempilot get <id>

# 更新記憶內容、標籤或重要性
mempilot update <id> --content "更新後的內容" --tags "新標籤1,新標籤2"

# 刪除記憶（會彈出確認提示）
mempilot delete <id>

# 強制刪除，跳過確認
mempilot delete <id> --force
```

### 🗂️ 會話管理

```bash
# 建立新會話
mempilot session create "project-alpha" --description "Alpha 專案記憶"

# 列出所有會話
mempilot session list

# 切換到指定會話
mempilot session switch "project-alpha"

# 檢視會話詳情
mempilot session info "project-alpha"

# 刪除會話
mempilot session delete "project-alpha"
```

### 🔍 搜尋與列表

```bash
# 關鍵字搜尋（TF-IDF 語義匹配）
mempilot search "python 非同步" --session "my-project" --limit 10

# 列出記憶（支援排序、分頁、標籤篩選）
mempilot list --session "my-project" --limit 20 --format table
mempilot list --sort importance --order desc --tag "python"
mempilot list --offset 20 --limit 20 --format json
```

### 🏷️ 標籤管理

```bash
# 列出所有標籤及使用次數
mempilot tag list

# 檢視指定標籤下的所有記憶
mempilot tag memories "python"
```

### 📤 匯入與匯出

```bash
# 匯出為 JSON
mempilot export --format json --output backup.json

# 匯出為 Markdown
mempilot export --format markdown --output memories.md

# 匯出為 CSV
mempilot export --format csv --output data.csv

# 僅匯出指定會話
mempilot export --format json --session "my-project" --output project.json

# 從 JSON 匯入
mempilot import --format json --input backup.json
```

### 🔄 記憶整合

```bash
# 合併相似記憶（相似度閾值 0.8）
mempilot consolidate --threshold 0.8

# 同時清理超過 90 天的低重要性記憶
mempilot consolidate --threshold 0.8 --cleanup-days 90 --cleanup-importance 2
```

### 📊 統計與儀表盤

```bash
# 檢視統計概覽
mempilot stats

# 開啟 TUI 互動式儀表盤
mempilot dashboard

# 自動重新整理儀表盤
mempilot dashboard --refresh
```

### ⚙️ 設定管理

```bash
# 檢視所有設定項
mempilot config --list

# 取得指定設定
mempilot config --get theme

# 修改設定
mempilot config --set theme ocean

# 重設為預設設定
mempilot config --reset
```

## 💡 設計思路與迭代規劃

### 設計理念

MemPilot 的核心設計哲學圍繞以下三個原則展開：

- **極簡主義**：零外部依賴，僅使用 Python 標準庫，降低部署複雜度和安全風險
- **實用至上**：TF-IDF 搜尋足以應對大多數關鍵字匹配場景，避免引入重量級的向量資料庫
- **可擴展性**：模組化架構設計，儲存層、搜尋層、展示層解耦，便於後續擴展

### 技術選型

| 決策點 | 選擇 | 理由 |
|:---|:---|:---|
| 儲存引擎 | SQLite | 內建於 Python 標準庫，無需額外安裝，單檔案部署 |
| 搜尋演算法 | TF-IDF | 純 Python 實現，適合中小規模文字檢索 |
| 設定管理 | JSON 檔案 | 輕量、可讀、易於版本控制 |
| 終端介面 | ANSI 跳脫碼 | 跨平台相容，無需額外 UI 框架 |

### 迭代規劃

- [x] **v1.0.0** — 核心功能：儲存、搜尋、會話、標籤、匯入匯出、TUI 儀表盤
- [ ] **v1.1.0** — 增強搜尋：支援模糊匹配、正則搜尋
- [ ] **v1.2.0** — 外掛系統：支援自訂儲存後端和搜尋策略
- [ ] **v2.0.0** — 向量搜尋：可選整合 sentence-transformers，提供語義向量檢索
- [ ] **v2.1.0** — 遠端同步：支援多裝置間的記憶資料同步
- [ ] **v3.0.0** — Agent SDK：提供 Python SDK，便於 AI Agent 直接整合呼叫

## 📦 安裝與部署

### 環境需求

- Python 3.8 或更高版本
- pip（Python 套件管理器）
- Git（用於複製倉庫）

### 安裝方式

```bash
# 方式一：從原始碼安裝（推薦）
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
pip install -e .

# 方式二：直接執行（無需安裝）
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
python -m mempilot --help
```

### 執行測試

```bash
# 安裝測試依賴
pip install pytest

# 執行全部 69 個單元測試
pytest tests/ -v
```

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！參與貢獻的步驟如下：

1. **Fork** 本倉庫到你的 GitHub 帳號
2. **Clone** 你 Fork 後的倉庫到本地
3. 建立功能分支：`git checkout -b feature/your-feature-name`
4. 編寫程式碼並確保通過所有測試：`pytest tests/ -v`
5. 提交程式碼：`git commit -m "feat: 描述你的變更"`
6. 推送到遠端：`git push origin feature/your-feature-name`
7. 提交 **Pull Request**，等待程式碼審查

### 貢獻規範

- 遵循 PEP 8 程式碼風格
- 為新功能編寫對應的單元測試
- 保持零外部依賴的原則
- 提交資訊遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<a id="english"></a>

<h1 align="center">🧠 MemPilot</h1>

<p align="center">
  <strong>Lightweight AI Agent Memory Management & Persistence Engine</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Tests-69%20passing-brightgreen.svg" alt="69 Tests Passing"/>
  <img src="https://img.shields.io/badge/Dependencies-Zero-orange.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-blue.svg" alt="v1.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/gitstq/MemPilot">GitHub</a> &nbsp;|&nbsp;
  <a href="https://github.com/gitstq/MemPilot/issues">Issues</a> &nbsp;|&nbsp;
  <a href="#quick-start">Quick Start</a>
</p>

---

# 🎉 Project Introduction

**MemPilot** is a lightweight memory management and persistence engine purpose-built for AI Agents. Implemented in pure Python with zero external dependencies, it leverages SQLite for reliable local storage and features a built-in TF-IDF semantic search engine to help AI Agents create, retrieve, categorize, and persist memories.

Whether you are building intelligent conversational assistants, automated workflows, or AI applications that require long-term memory capabilities, MemPilot provides an out-of-the-box memory management solution.

## ✨ Core Features

| Feature | Description |
|:---|:---|
| 💾 **Multi-backend Storage** | SQLite by default, with export support for JSON / Markdown / CSV |
| 🗂️ **Multi-session Management** | Create, switch, list, and delete independent memory sessions |
| 🔍 **TF-IDF Semantic Search** | Pure Python keyword search engine with no external dependencies |
| 🏷️ **Tagging & Categorization** | Flexible tagging system with tag-based filtering and organization |
| ⭐ **Importance Scoring** | Auto-calculated + manual override, 1-10 intelligent weight assessment |
| 🔄 **Memory Consolidation** | Automatically merge similar memories and clean up stale low-value entries |
| 📊 **TUI Dashboard** | In-terminal visual panel with 3 built-in ANSI color themes |
| 📤 **Import & Export** | Import and export in JSON, Markdown, and CSV formats |
| 📈 **Statistics & Analytics** | Multi-dimensional stats including memory count, tag distribution, and session activity |
| ⚡ **Zero External Dependencies** | Only requires Python 3.8+ standard library — install and go |

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                    CLI Entry Layer                   │
│              (argparse command-line parsing)          │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │  Memory  │  │ Session  │  │   Search Engine  │  │
│  │ Manager  │  │ Manager  │  │   TF-IDF Search  │  │
│  └────┬─────┘  └────┬─────┘  └────────┬─────────┘  │
│       │              │                  │            │
│  ┌────┴──────────────┴──────────────────┴─────────┐  │
│  │              Storage Layer                      │  │
│  │         (SQLite / JSON / CSV / Markdown)       │  │
│  └────────────────────┬───────────────────────────┘  │
│                       │                              │
├───────────────────────┼──────────────────────────────┤
│  ┌──────────┐  ┌─────┴──────┐  ┌────────────────┐   │
│  │   TUI    │  │   Config   │  │  Import/Export │   │
│  │  Theme   │  │  Manager   │  │   Engine       │   │
│  └──────────┘  └────────────┘  └────────────────┘   │
├─────────────────────────────────────────────────────┤
│                  TUI Dashboard                        │
│            (ANSI colored terminal visual panel)       │
└─────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot

# Install in development mode
pip install -e .

# Or run directly without installing
python -m mempilot
```

### Five-Minute Guide

```bash
# 1️⃣ Create a session
mempilot session create "my-project" --description "My AI coding project"

# 2️⃣ Add memories
mempilot add "Use async/await for I/O operations" --tags "python,async,best-practice" --importance 5
mempilot add "Database schema uses PostgreSQL 15" --tags "database,postgres,schema"

# 3️⃣ Search memories
mempilot search "async python" --limit 5

# 4️⃣ View the dashboard
mempilot dashboard

# 5️⃣ Export memories
mempilot export --format markdown --output memories.md
```

## 📖 Detailed Usage Guide

### 💾 Memory Management

```bash
# Add a new memory
mempilot add "Remember to review the Pull Request" --tags "work,review" --importance 7

# View details of a specific memory
mempilot get <id>

# Update memory content, tags, or importance
mempilot update <id> --content "Updated content" --tags "new-tag1,new-tag2"

# Delete a memory (confirmation prompt will appear)
mempilot delete <id>

# Force delete without confirmation
mempilot delete <id> --force
```

### 🗂️ Session Management

```bash
# Create a new session
mempilot session create "project-alpha" --description "Alpha project memories"

# List all sessions
mempilot session list

# Switch to a specific session
mempilot session switch "project-alpha"

# View session details
mempilot session info "project-alpha"

# Delete a session
mempilot session delete "project-alpha"
```

### 🔍 Search & Listing

```bash
# Keyword search (TF-IDF semantic matching)
mempilot search "python async" --session "my-project" --limit 10

# List memories (supports sorting, pagination, tag filtering)
mempilot list --session "my-project" --limit 20 --format table
mempilot list --sort importance --order desc --tag "python"
mempilot list --offset 20 --limit 20 --format json
```

### 🏷️ Tag Management

```bash
# List all tags with usage counts
mempilot tag list

# View all memories under a specific tag
mempilot tag memories "python"
```

### 📤 Import & Export

```bash
# Export to JSON
mempilot export --format json --output backup.json

# Export to Markdown
mempilot export --format markdown --output memories.md

# Export to CSV
mempilot export --format csv --output data.csv

# Export a specific session only
mempilot export --format json --session "my-project" --output project.json

# Import from JSON
mempilot import --format json --input backup.json
```

### 🔄 Memory Consolidation

```bash
# Merge similar memories (similarity threshold 0.8)
mempilot consolidate --threshold 0.8

# Also clean up low-importance memories older than 90 days
mempilot consolidate --threshold 0.8 --cleanup-days 90 --cleanup-importance 2
```

### 📊 Statistics & Dashboard

```bash
# View statistics overview
mempilot stats

# Open the interactive TUI dashboard
mempilot dashboard

# Auto-refresh the dashboard
mempilot dashboard --refresh
```

### ⚙️ Configuration Management

```bash
# List all configuration options
mempilot config --list

# Get a specific configuration value
mempilot config --get theme

# Set a configuration value
mempilot config --set theme ocean

# Reset to default configuration
mempilot config --reset
```

## 💡 Design Philosophy & Roadmap

### Design Principles

MemPilot's core design philosophy revolves around three guiding principles:

- **Minimalism**: Zero external dependencies — only the Python standard library is used, reducing deployment complexity and security risk
- **Pragmatism**: TF-IDF search is sufficient for most keyword matching scenarios, avoiding the overhead of heavy vector databases
- **Extensibility**: Modular architecture with decoupled storage, search, and presentation layers for easy future expansion

### Technical Decisions

| Decision | Choice | Rationale |
|:---|:---|:---|
| Storage Engine | SQLite | Built into Python's standard library, no extra install, single-file deployment |
| Search Algorithm | TF-IDF | Pure Python implementation, well-suited for small-to-medium scale text retrieval |
| Config Management | JSON file | Lightweight, readable, easy to version control |
| Terminal UI | ANSI escape codes | Cross-platform compatible, no additional UI framework needed |

### Roadmap

- [x] **v1.0.0** — Core features: storage, search, sessions, tags, import/export, TUI dashboard
- [ ] **v1.1.0** — Enhanced search: fuzzy matching and regex search support
- [ ] **v1.2.0** — Plugin system: custom storage backends and search strategies
- [ ] **v2.0.0** — Vector search: optional sentence-transformers integration for semantic vector retrieval
- [ ] **v2.1.0** — Remote sync: cross-device memory data synchronization
- [ ] **v3.0.0** — Agent SDK: Python SDK for direct AI Agent integration

## 📦 Installation & Deployment

### Prerequisites

- Python 3.8 or later
- pip (Python package manager)
- Git (for cloning the repository)

### Installation Methods

```bash
# Method 1: Install from source (recommended)
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
pip install -e .

# Method 2: Run directly (no installation needed)
git clone https://github.com/gitstq/MemPilot.git
cd MemPilot
python -m mempilot --help
```

### Running Tests

```bash
# Install test dependencies
pip install pytest

# Run all 69 unit tests
pytest tests/ -v
```

## 🤝 Contributing

Contributions are welcome and appreciated! Here is how you can contribute:

1. **Fork** this repository to your GitHub account
2. **Clone** your forked repository locally
3. Create a feature branch: `git checkout -b feature/your-feature-name`
4. Write your code and ensure all tests pass: `pytest tests/ -v`
5. Commit your changes: `git commit -m "feat: describe your changes"`
6. Push to remote: `git push origin feature/your-feature-name`
7. Submit a **Pull Request** and wait for code review

### Contribution Guidelines

- Follow PEP 8 code style conventions
- Write unit tests for new features
- Maintain the zero-external-dependency principle
- Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```
