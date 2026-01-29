# 环境配置和运行指南

## 📋 **系统要求**

### **必需软件**
- **Node.js**: >= 16.0.0 ([下载链接](https://nodejs.org/))
- **Python**: >= 3.8 ([下载链接](https://www.python.org/downloads/))
- **Git**: 最新版本 ([下载链接](https://git-scm.com/))

### **推荐工具**
- **VS Code**: 代码编辑器
- **MetaMask**: 浏览器钱包插件
- **Postman**: API测试工具

## 🚀 **快速开始**

### **1. 克隆项目**
```bash
git clone [您的GitHub仓库地址]
cd crosschain-tokenpool
```

### **2. 安装Node.js依赖**
```bash
npm install
```

### **3. 安装Python依赖**
```bash
cd python
pip install -r requirements.txt
cd ..
```

### **4. 环境配置**
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，填入必要配置
# 注意：.env文件包含私钥，不要提交到Git
```

### **5. 编译智能合约**
```bash
npx hardhat compile
```

### **6. 运行测试验证**
```bash
# 智能合约测试
npx hardhat test

# Python后端测试
cd python && pytest tests/ -v && cd ..
```

## ⚙️ **详细配置**

### **环境变量配置 (.env)**
创建 `.env` 文件并填入以下配置：

```bash
# 私钥配置 (测试用，不要使用真实私钥)
PRIVATE_KEY=0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef

# RPC节点配置
ETHEREUM_RPC_URL=https://eth-mainnet.alchemyapi.io/v2/YOUR_API_KEY
BSC_RPC_URL=https://bsc-dataseed1.binance.org/
POLYGON_RPC_URL=https://polygon-rpc.com/

# 合约地址 (部署后填入)
ETH_POOL_ADDRESS=
BSC_POOL_ADDRESS=
POLYGON_POOL_ADDRESS=

# API配置
FLASK_ENV=development
FLASK_DEBUG=true

# 管理者地址
MANAGER_ADDRESS=0x70997970C51812dc3A010C7d01b50e0d17dc79C8
```

### **Hardhat网络配置**
`hardhat.config.js` 已配置好主要网络，包括：
- Localhost (本地测试)
- Ethereum Mainnet
- BSC Mainnet
- Polygon Mainnet
- 各种测试网

## 🏃 **运行项目**

### **本地开发环境**

#### **1. 启动本地区块链**
```bash
# 终端1：启动Hardhat本地网络
npx hardhat node
```

#### **2. 部署合约**
```bash
# 终端2：部署到本地网络
npx hardhat run scripts/deploy.js --network localhost
```

#### **3. 启动Python API服务**
```bash
# 终端3：启动后端API
cd python/src
python app.py
```

#### **4. 验证系统运行**
```bash
# 终端4：测试API
curl http://localhost:5000/health

# 运行完整演示
npx hardhat run scripts/visual-demo.js
```

### **测试网部署**

#### **1. 获取测试币**
- **Ethereum Sepolia**: [Sepolia Faucet](https://sepoliafaucet.com/)
- **BSC Testnet**: [BSC Faucet](https://testnet.binance.org/faucet-smart)

#### **2. 部署到测试网**
```bash
# 部署到Sepolia测试网
npx hardhat run scripts/deploy.js --network sepolia

# 部署到BSC测试网
npx hardhat run scripts/deploy.js --network bscTestnet
```

#### **3. 验证合约**
```bash
# 验证Sepolia合约
npx hardhat verify --network sepolia <合约地址> <构造函数参数>

# 验证BSC测试网合约
npx hardhat verify --network bscTestnet <合约地址> <构造函数参数>
```

## 🧪 **测试指南**

### **智能合约测试**
```bash
# 运行所有测试
npx hardhat test

# 运行特定测试文件
npx hardhat test test/CorrectHTLC.test.js

# 查看测试覆盖率
npx hardhat coverage
```

### **Python后端测试**
```bash
cd python

# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_cross_chain_coordinator.py -v

# 查看测试覆盖率
pytest --cov=src tests/
```

### **集成测试**
```bash
# 运行完整的跨链演示
npx hardhat run scripts/visual-demo.js

# 测试API功能
cd python/src && python app.py &
curl http://localhost:5000/config
curl http://localhost:5000/admin/pool-info/ethereum
```

## 🔧 **常见问题解决**

### **Node.js相关**
```bash
# 清理依赖重新安装
rm -rf node_modules package-lock.json
npm install

# 清理Hardhat缓存
npx hardhat clean
npx hardhat compile
```

### **Python相关**
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 重新安装依赖
pip install -r requirements.txt
```

### **合约部署问题**
```bash
# 检查网络连接
npx hardhat console --network localhost

# 检查账户余额
npx hardhat run scripts/check-balance.js --network localhost

# 重新部署
npx hardhat run scripts/deploy.js --network localhost --reset
```

### **API服务问题**
```bash
# 检查Python配置
cd python/src
python -c "from config import config; print(config.validate_config())"

# 检查端口占用
lsof -i :5000  # Mac/Linux
netstat -ano | findstr :5000  # Windows
```

## 📚 **开发工作流**

### **日常开发**
1. 拉取最新代码：`git pull origin main`
2. 安装/更新依赖：`npm install && cd python && pip install -r requirements.txt`
3. 运行测试：`npm test && cd python && pytest`
4. 开发功能
5. 提交代码：`git add . && git commit -m "描述" && git push`

### **添加新功能**
1. 创建功能分支：`git checkout -b feature/new-feature`
2. 开发和测试
3. 更新文档
4. 提交PR

### **部署流程**
1. 测试网验证
2. 代码审查
3. 主网部署
4. 监控和维护

## 🆘 **获取帮助**

- **文档**: 查看项目根目录下的各种.md文件
- **Issues**: 在GitHub上提交问题
- **讨论**: 使用GitHub Discussions
- **联系**: 发邮件给项目维护者

## 🔒 **安全注意事项**

- ⚠️ **永远不要提交私钥到Git**
- ⚠️ **测试网和主网使用不同的私钥**
- ⚠️ **定期更新依赖包**
- ⚠️ **生产环境前进行安全审计**

---

**祝您开发愉快！如有问题请随时联系团队成员。** 🚀
