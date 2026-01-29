# Cross-Chain Token Pool

一个支持ETH、BSC和BTC之间跨链转移的代币池系统，使用HTLC（哈希时间锁合约）和Schnorr适配器签名确保跨链操作的原子性和安全性。

## 🌟 特性

- ✅ **多链支持**：支持ETH ↔ BSC和ETH → BTC跨链转移
- ✅ **HTLC机制**：使用哈希时间锁合约确保跨链原子性
- ✅ **Schnorr签名**：BTC链使用Schnorr适配器签名实现安全转移
- ✅ **中间代币机制**：通过中间代币实现跨链价值转移
- ✅ **中继节点架构**：支持多中继节点路由转发
- ✅ **数据库持久化**：可选的数据持久化支持
- ✅ **错误处理**：完善的错误处理和重试机制

## 📋 系统架构

### 跨链流程

```
usera → managera → 中继节点1 → 中继节点2 → ... → managerb → userb
```

### 关键机制

1. **合约链之间（ETH ↔ BSC）**：通过智能合约进行转移
2. **BTC链最后三个节点**：使用Schnorr适配器签名
3. **中间代币机制**：managera到managerb之间转移的是跨链中间代币，而非真实资金

详细架构说明请参考：[跨链架构说明](md/跨链架构说明.md)

## 🚀 快速开始

> 💡 **新用户？** 查看 [快速开始指南](QUICK_START.md) 获取5分钟快速入门教程。

### 前置条件

- Node.js >= 16.0.0
- Python >= 3.8
- Git（用于克隆仓库）

### 安装步骤

#### 1. 克隆仓库

```bash
# 替换yourusername为实际的GitHub用户名
git clone https://github.com/yourusername/crosschain-tokenpool.git
cd crosschain-tokenpool
```

或者直接下载ZIP文件并解压。

#### 2. 安装Node.js依赖

```bash
npm install
```

#### 3. 安装Python依赖

```bash
cd python
pip install -r requirements.txt
cd ..
```

#### 4. 配置环境变量（可选）

对于本地演示，通常不需要配置`.env`文件。如果需要自定义配置：

```bash
# 复制示例文件
cp .env.example .env

# 编辑.env文件，填入您的配置
```

**注意**：`.env`文件包含敏感信息，不会被提交到GitHub。请参考`.env.example`了解可配置项。

### 运行演示

#### ETH到BSC跨链演示

**终端1：启动Hardhat节点**
```bash
npx hardhat node
```

**终端2：运行演示脚本**
```bash
npx hardhat run scripts/visual-demo.js --network localhost
```

#### ETH到BTC跨链演示

**终端1：启动Hardhat节点**
```bash
npx hardhat node
```

**终端2：运行ETH链演示**
```bash
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**终端3：运行BTC链演示（Python）**
```bash
cd python/src
python eth_to_btc_demo.py
```

详细运行步骤请参考：
- [ETH到BSC演示指南](md/DEMO_GUIDE.md)
- [ETH到BTC运行步骤](md/ETH_TO_BTC_运行步骤.md)
- [快速运行命令](md/DEMO_COMMANDS.md)

## 📁 项目结构

```
crosschain-tokenpool/
├── contracts/              # Solidity智能合约
│   └── CrossChainTokenPool.sol
├── scripts/               # Hardhat演示脚本
│   ├── visual-demo.js     # ETH到BSC演示
│   └── eth-to-btc-demo.js # ETH到BTC演示
├── python/                # Python后端
│   ├── src/
│   │   ├── app.py                    # Flask API服务
│   │   ├── cross_chain_coordinator.py # 跨链协调器
│   │   ├── eth_to_btc_coordinator.py  # ETH到BTC协调器
│   │   ├── btc_relay_node.py          # BTC中继节点
│   │   ├── btc_manager.py             # BTC资金管理者
│   │   ├── database.py                # 数据库存储层
│   │   └── error_handler.py           # 错误处理模块
│   └── requirements.txt
├── schnorr/               # Schnorr签名实现
│   ├── crypto_core.py
│   └── wallet_agent.py
├── md/                    # 文档目录
│   ├── DEMO_GUIDE.md      # 演示指南
│   ├── 跨链架构说明.md    # 架构说明
│   └── API接口文档.md     # API文档
└── frontend/              # 前端界面（可选）
```

## 📚 文档

- [跨链架构说明](md/跨链架构说明.md) - 详细的架构和流程说明
- [演示指南](md/DEMO_GUIDE.md) - 完整的演示步骤
- [API接口文档](md/API接口文档.md) - RESTful API文档
- [ETH到BTC指南](md/ETH_TO_BTC_GUIDE.md) - ETH到BTC跨链详细说明
- [项目改进建议](md/项目改进建议.md) - 未来改进方向

## 🔧 开发

### 运行测试

```bash
# Solidity合约测试
npx hardhat test

# Python测试
cd python
pytest
```

### 启动API服务

```bash
cd python/src
python app.py
```

API服务将在 `http://localhost:5000` 启动

### 代码规范

- Solidity: 遵循Solidity Style Guide
- Python: 遵循PEP 8规范
- 使用类型提示提高代码可读性

## 🔐 安全注意事项

1. **私钥安全**：不要将私钥提交到GitHub，使用环境变量管理
2. **测试环境**：在生产环境使用前，充分测试所有功能
3. **资金管理**：Manager需要管理大量资金，确保安全措施到位
4. **中继节点**：中继节点需要被信任，未来可考虑去中心化方案

## 🤝 贡献

欢迎提交Issue和Pull Request！

详细贡献指南请参考：[CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 许可证

MIT License

## 🙏 致谢

- Hardhat - 以太坊开发环境
- Web3.py - Python以太坊库
- ECPy - 椭圆曲线密码学库

## 📞 联系方式

如有问题，请提交Issue或联系项目维护者。
