# GitHub上传指南

本指南将帮助您将项目上传到GitHub，方便其他人运行和使用。

## 🎯 快速上传（推荐）

### 使用提供的脚本（最简单）

**Windows用户：**

1. **双击运行** `上传到GitHub.bat` 文件
2. 按照提示操作

或者：

1. **右键点击** `上传到GitHub.ps1` 文件
2. 选择"使用PowerShell运行"
3. 按照提示操作

脚本会自动：
- ✅ 检查Git仓库状态
- ✅ 检查敏感文件
- ✅ 添加文件到Git
- ✅ 引导您完成上传过程

### 手动上传步骤

如果您更喜欢手动操作，请继续阅读下面的详细步骤。

## 📋 上传前准备

### 1. 检查.gitignore文件

确保`.gitignore`文件包含以下内容（已包含）：

- `node_modules/` - Node.js依赖
- `python/venv/` - Python虚拟环境
- `.env` - 环境变量文件（包含敏感信息）
- `*.db` - 数据库文件
- `artifacts/` - 编译产物
- `cache/` - 缓存文件

### 2. 创建.env.example文件

已创建`.env.example`文件作为配置模板，用户可以根据此文件创建自己的`.env`文件。

### 3. 检查敏感信息

确保以下文件不会被提交：
- ✅ `.env` - 已在.gitignore中
- ✅ 私钥文件
- ✅ 数据库文件（*.db, *.sqlite）

## 🚀 上传步骤

### 方法一：使用提供的脚本（最简单）⭐

**Windows用户推荐使用此方法：**

1. **双击运行** `上传到GitHub.bat` 文件
   - 或者右键点击 `上传到GitHub.ps1`，选择"使用PowerShell运行"
2. 按照脚本提示操作
3. 脚本会自动引导您完成上传过程

### 方法二：使用Git命令行（推荐）

#### 步骤1：初始化Git仓库（如果还没有）

```bash
cd d:\crosschain-tokenpool
git init
```

#### 步骤2：添加所有文件

```bash
git add .
```

#### 步骤3：提交更改

```bash
git commit -m "Initial commit: Cross-chain token pool with ETH-BSC and ETH-BTC support"
```

#### 步骤4：在GitHub上创建新仓库

1. 登录GitHub
2. 点击右上角的"+"号，选择"New repository"
3. 填写仓库名称（例如：`crosschain-tokenpool`）
4. 选择Public或Private
5. **不要**勾选"Initialize this repository with a README"（因为我们已经有了）
6. 点击"Create repository"

#### 步骤5：添加远程仓库并推送

```bash
# 添加远程仓库（替换为您的GitHub用户名和仓库名）
git remote add origin https://github.com/yourusername/crosschain-tokenpool.git

# 推送到GitHub
git branch -M main
git push -u origin main
```

### 方法二：使用GitHub Desktop

1. 下载并安装[GitHub Desktop](https://desktop.github.com/)
2. 打开GitHub Desktop
3. 点击"File" → "Add Local Repository"
4. 选择项目目录：`d:\crosschain-tokenpool`
5. 点击"Publish repository"
6. 填写仓库名称和描述
7. 选择是否公开
8. 点击"Publish Repository"

### 方法三：使用VS Code

1. 在VS Code中打开项目
2. 点击左侧的源代码管理图标（或按Ctrl+Shift+G）
3. 点击"..."菜单，选择"Publish to GitHub"
4. 按照提示操作

## ✅ 上传后检查清单

上传完成后，请检查以下内容：

- [ ] README.md文件存在且内容完整
- [ ] .gitignore文件正确配置
- [ ] .env.example文件存在
- [ ] 所有必要的文档都在md/目录中
- [ ] package.json和requirements.txt存在
- [ ] 没有敏感信息被提交（私钥、密码等）

## 📝 让其他人更容易使用

### 1. 完善README.md

已创建主README.md文件，包含：
- ✅ 项目介绍
- ✅ 快速开始指南
- ✅ 项目结构说明
- ✅ 文档链接

### 2. 添加使用示例

在README.md中已包含：
- ✅ 安装步骤
- ✅ 运行演示的命令
- ✅ 文档链接

### 3. 创建GitHub Actions（可选）

可以创建`.github/workflows/ci.yml`来自动化测试：

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
        with:
          node-version: '16'
      - uses: actions/setup-python@v2
        with:
          python-version: '3.8'
      - run: npm install
      - run: pip install -r python/requirements.txt
      - run: npx hardhat test
      - run: cd python && pytest
```

## 🔄 后续更新

每次更新代码后：

```bash
git add .
git commit -m "描述您的更改"
git push
```

## 📚 推荐的仓库设置

### 1. 添加仓库描述

在GitHub仓库页面，点击"Settings" → "General"，添加描述：
```
Cross-chain token pool supporting ETH, BSC, and BTC transfers using HTLC and Schnorr signatures
```

### 2. 添加主题标签（Topics）

在仓库页面点击"Add topics"，添加：
- `blockchain`
- `cross-chain`
- `ethereum`
- `bitcoin`
- `defi`
- `htlc`
- `schnorr-signature`

### 3. 添加许可证

项目使用MIT License，可以在GitHub上添加LICENSE文件。

### 4. 添加贡献指南（可选）

创建`CONTRIBUTING.md`文件，说明如何贡献代码。

## 🎯 快速命令参考

```bash
# 初始化仓库（首次）
git init
git add .
git commit -m "Initial commit"

# 添加远程仓库
git remote add origin https://github.com/yourusername/crosschain-tokenpool.git

# 推送代码
git push -u origin main

# 后续更新
git add .
git commit -m "Update description"
git push
```

## ⚠️ 注意事项

1. **不要提交.env文件**：确保.env在.gitignore中
2. **检查文件大小**：大文件（>100MB）可能无法上传
3. **检查敏感信息**：确保没有私钥、密码等敏感信息
4. **README要清晰**：确保README.md包含足够的信息让其他人理解和使用项目

## 📞 需要帮助？

如果遇到问题：
1. 检查Git是否已安装：`git --version`
2. 检查GitHub连接：`git remote -v`
3. 查看Git状态：`git status`
4. 查看Git日志：`git log`

祝您上传顺利！🎉
