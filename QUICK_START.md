# 快速开始指南

本指南将帮助您快速运行跨链代币池演示。

## ⚡ 5分钟快速开始

### 1. 安装依赖

```bash
# 安装Node.js依赖
npm install

# 安装Python依赖
cd python
pip install -r requirements.txt
cd ..
```

### 2. 启动Hardhat节点

打开**终端1**：

```bash
npx hardhat node
```

保持此终端运行，Hardhat节点将在 `http://127.0.0.1:8545` 启动。

### 3. 运行ETH到BSC演示

打开**终端2**：

```bash
npx hardhat run scripts/visual-demo.js --network localhost
```

### 4. 运行ETH到BTC演示

**终端2：运行ETH链部分**
```bash
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**终端3：运行BTC链部分（Python）**
```bash
cd python/src
python eth_to_btc_demo.py
```

## 📋 前置要求

- **Node.js** >= 16.0.0
- **Python** >= 3.8
- **npm** 或 **yarn**

## 🔧 配置（可选）

如果需要自定义配置，创建`.env`文件：

```bash
# 复制示例文件
cp .env.example .env

# 编辑.env文件，填入您的配置
```

## 📚 更多信息

- [完整演示指南](md/DEMO_GUIDE.md)
- [ETH到BTC运行步骤](md/ETH_TO_BTC_运行步骤.md)
- [API接口文档](md/API接口文档.md)

## ❓ 常见问题

### Q: Hardhat节点启动失败？
A: 确保端口8545未被占用，或修改`hardhat.config.js`中的端口配置。

### Q: Python依赖安装失败？
A: 确保使用Python 3.8+，建议使用虚拟环境：
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Q: 中文显示乱码？
A: Windows PowerShell用户请使用提供的`.ps1`或`.bat`脚本运行Python演示。

## 🆘 需要帮助？

- 查看[完整文档](md/)
- 提交[Issue](https://github.com/yourusername/crosschain-tokenpool/issues)
- 阅读[常见问题](md/DEMO_GUIDE.md#常见问题)
