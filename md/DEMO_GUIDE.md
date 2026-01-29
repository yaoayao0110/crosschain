# 跨链转移演示指南

本文档包含ETH到BSC和ETH到BTC跨链转移的完整演示命令。

## 📋 前置条件

### 1. 安装依赖
```bash
# 安装Node.js依赖
npm install

# 安装Python依赖
cd python
pip install -r requirements.txt
cd ..
```

### 2. 启动Hardhat本地节点
```bash
# 在终端1中运行（保持运行）
npx hardhat node
```

---

## 🚀 ETH到BSC跨链转移演示

### 方法一：使用可视化演示脚本（推荐）

#### 步骤1：启动Hardhat节点
```bash
# 终端1：启动Hardhat本地网络
npx hardhat node
```

#### 步骤2：运行可视化演示脚本
```bash
# 终端2：运行ETH到BSC跨链演示
npx hardhat run scripts/visual-demo.js --network localhost
```

**演示内容：**
- ✅ 部署ETH链和BSC链的合约
- ✅ 初始化资金池
- ✅ Alice在ETH链用ETH兑换代币（CCETH）
- ✅ Alice发起跨链转移（ETH链 → BSC链）
- ✅ 系统在BSC链准备代币
- ✅ Alice确认转移（销毁ETH链代币）
- ✅ 系统自动释放BSC链代币给Bob
- ✅ Bob在BSC链将代币兑换为BNB

### 方法二：使用Python API服务

#### 步骤1：启动Hardhat节点
```bash
# 终端1：启动Hardhat本地网络
npx hardhat node
```

#### 步骤2：部署合约
```bash
# 终端2：部署合约到本地网络
npx hardhat run scripts/deploy.js --network localhost
```

#### 步骤3：启动Python API服务
```bash
# 终端3：启动Python后端API
cd python/src
python app.py
```

#### 步骤4：使用API发起跨链转移

**4.1 发起跨链交换（ETH → BSC）**
```bash
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "ethereum",
    "target_chain": "bsc",
    "sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    "recipient": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
    "amount": "2000000000000000000"
  }'
```

**4.2 查询交换状态**
```bash
curl http://localhost:5000/cross-chain/status/<swap_id>
```

**4.3 完成跨链交换**
```bash
curl -X POST http://localhost:5000/cross-chain/complete/<swap_id>
```

---

## 🚀 ETH到BTC跨链转移演示

### 完整演示流程（需要3个终端）

#### 步骤1：启动Hardhat节点
```bash
# 终端1：启动Hardhat本地网络（保持运行）
npx hardhat node
```

#### 步骤2：运行ETH链演示脚本
```bash
# 终端2：运行ETH链端演示（JavaScript）
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**演示内容：**
- ✅ 部署ETH链合约并初始化
- ✅ Alice获取CCETH代币
- ✅ Alice发起ETH到BTC跨链转移
- ✅ 锁定CCETH代币
- ✅ 发出CrossChainInitiated事件

#### 步骤3：运行BTC链演示脚本（Python端）

**方法A：使用PowerShell脚本（推荐，解决中文显示问题）**
```powershell
# 终端3：运行BTC链端演示（Python）
cd d:\crosschain-tokenpool\python\src
.\run_eth_to_btc_demo.ps1
```

**方法B：使用批处理文件**
```cmd
# 终端3：运行BTC链端演示（Python）
cd d:\crosschain-tokenpool\python\src
run_eth_to_btc_demo.bat
```

**方法C：手动设置编码后运行**
```powershell
# 终端3：运行BTC链端演示（Python）
cd d:\crosschain-tokenpool\python\src
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null
$env:PYTHONIOENCODING='utf-8'
python eth_to_btc_demo.py
```

**演示内容：**
- ✅ 初始化BTC链模拟器
- ✅ 创建公证人中继节点
- ✅ 创建BTC资金管理者
- ✅ 创建BTC接收用户（Bob）
- ✅ 中继节点监听ETH链事件
- ✅ 协调BTC链Schnorr签名流程
- ✅ 中继节点生成适配器签名
- ✅ BTC资金管理者生成适配器签名
- ✅ 验证适配器签名
- ✅ 锁定BTC资金
- ✅ 模拟ETH链secret揭示
- ✅ 完成BTC交易并释放资金给Bob

---

## 📊 演示对比

### ETH到BSC vs ETH到BTC

| 特性 | ETH到BSC | ETH到BTC |
|------|----------|----------|
| **目标链类型** | 智能合约链 | 非智能合约链 |
| **安全机制** | HTLC智能合约 | Schnorr适配器签名 |
| **中继节点** | 不需要 | 需要（公证人中继节点） |
| **签名方式** | 智能合约调用 | Schnorr签名聚合 |
| **演示脚本** | `visual-demo.js` | `eth-to-btc-demo.js` + `eth_to_btc_demo.py` |
| **终端数量** | 2个 | 3个 |

### 相同点

1. **ETH链流程一致**：
   - Alice发起跨链转移（锁定CCETH）
   - 发出CrossChainInitiated事件
   - Alice揭示secret（销毁CCETH）
   - 发出SecretRevealed事件

2. **中继节点监听一致**：
   - 监听ETH链上的CrossChainInitiated事件
   - 监听ETH链上的SecretRevealed事件

3. **原子性保证**：
   - ETH链销毁 + 目标链释放同时完成

### 不同点

1. **目标链处理**：
   - ETH到BSC：调用智能合约的`managerRespondToCrossChain`和`autoCompleteManagerLock`
   - ETH到BTC：使用Schnorr适配器签名协调三方（中继节点、资金管理者、接收用户）

2. **签名机制**：
   - ETH到BSC：智能合约验证
   - ETH到BTC：Schnorr签名验证

---

## 🔧 快速演示命令（一键运行）

### ETH到BSC快速演示
```bash
# 终端1：启动节点
npx hardhat node

# 终端2：运行演示
npx hardhat run scripts/visual-demo.js --network localhost
```

### ETH到BTC快速演示
```bash
# 终端1：启动节点
npx hardhat node

# 终端2：ETH链演示
npx hardhat run scripts/eth-to-btc-demo.js --network localhost

# 终端3：BTC链演示（PowerShell）
cd python/src
.\run_eth_to_btc_demo.ps1
```

---

## 📝 演示要点说明

### ETH到BSC演示要点
1. **智能合约自动化**：系统自动在BSC链响应ETH链事件
2. **HTLC机制**：哈希时间锁合约确保原子性
3. **双向支持**：支持ETH→BSC和BSC→ETH双向跨链

### ETH到BTC演示要点
1. **公证人中继节点**：连接ETH链和BTC链的桥梁
2. **Schnorr适配器签名**：
   - 适配器签名包含秘密t的信息但不泄露t
   - 只有知道t的人才能完成签名
   - 一旦签名完成，任何人都可以提取t
3. **三方协调**：中继节点、资金管理者、接收用户三方参与
4. **BTC链模拟**：使用BTC链模拟器演示Schnorr签名流程

---

## ⚠️ 注意事项

1. **Hardhat节点必须运行**：所有演示都需要Hardhat节点在运行
2. **编码问题**：ETH到BTC演示需要设置UTF-8编码以正确显示中文
3. **端口占用**：确保8545端口（Hardhat）和5000端口（API）未被占用
4. **依赖安装**：确保所有依赖都已正确安装

---

## 🆘 常见问题

### Q1: Hardhat节点连接失败
**A:** 确保Hardhat节点正在运行，检查8545端口是否被占用

### Q2: Python脚本中文乱码
**A:** 使用提供的PowerShell脚本或批处理文件运行，它们会自动设置UTF-8编码

### Q3: 合约部署失败
**A:** 检查Hardhat节点是否正常运行，确保账户有足够的ETH余额

### Q4: API服务启动失败
**A:** 检查`.env`文件配置，确保所有必需的配置都已设置

---

## 📚 相关文档

- [如何运行跨链转移](./如何运行跨链转移.md)
- [ETH到BTC跨链指南](./ETH_TO_BTC_GUIDE.md)
- [API使用指南](./API_Usage_Guide.md)
- [项目概览](./PROJECT_OVERVIEW.md)

---

**最后更新**: 2026-01-29  
**版本**: v1.0.0
