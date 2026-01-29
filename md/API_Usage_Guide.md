# 跨链代币池 API 使用指南

## 📋 **目录**
- [基础API](#基础api)
- [管理者功能API](#管理者功能api)
- [跨链交换API](#跨链交换api)
- [演示脚本](#演示脚本)
- [常见问题](#常见问题)

## 🚀 **快速启动**

### **启动服务**
```bash
# 1. 启动本地区块链网络
npx hardhat node

# 2. 部署合约
npx hardhat run scripts/deploy.js --network localhost

# 3. 启动Python API服务
cd python/src && python app.py

# 4. 验证服务状态
curl http://localhost:5000/health
```

## 🔧 **基础API**

### **1. 健康检查**
```bash
curl http://localhost:5000/health
```
**响应:**
```json
{"status": "healthy"}
```

### **2. 获取配置信息**
```bash
curl http://localhost:5000/config
```
**响应:**
```json
{
  "supported_chains": ["ethereum", "bsc"],
  "default_time_lock": 100,
  "version": "1.0.0"
}
```

### **3. 查询账户余额**
```bash
# 查询ETH链余额
curl "http://localhost:5000/balance/ethereum/0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

# 查询BSC链余额
curl "http://localhost:5000/balance/bsc/0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
```
**响应:**
```json
{
  "chain": "ethereum",
  "address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
  "balance": "1000000000000000000000",
  "formatted_balance": "1000.0 CCETH"
}
```

## ⚙️ **管理者功能API**

### **1. 获取当前汇率**
```bash
# 获取ETH链汇率
curl http://localhost:5000/admin/exchange-rate/ethereum

# 获取BSC链汇率
curl http://localhost:5000/admin/exchange-rate/bsc
```
**响应:**
```json
{
  "chain": "ethereum",
  "exchange_rate": "1000000000000000000000",
  "exchange_rate_formatted": "1 ETH = 1000000000000000000000 tokens",
  "native_symbol": "ETH"
}
```

### **2. 设置新汇率**
```bash
# 设置ETH链汇率为1500 tokens per ETH
curl -X POST http://localhost:5000/admin/exchange-rate/ethereum \
  -H "Content-Type: application/json" \
  -d '{"new_rate": "1500000000000000000000"}'

# 设置BSC链汇率为1200 tokens per BNB
curl -X POST http://localhost:5000/admin/exchange-rate/bsc \
  -H "Content-Type: application/json" \
  -d '{"new_rate": "1200000000000000000000"}'
```
**响应:**
```json
{
  "success": true,
  "chain": "ethereum",
  "old_rate": "1000000000000000000000",
  "new_rate": "1500000000000000000000",
  "old_rate_formatted": "1 ETH = 1000000000000000000000 tokens",
  "new_rate_formatted": "1 ETH = 1500000000000000000000 tokens",
  "transaction_hash": "0x1234567890abcdef...",
  "block_number": 12345
}
```

### **3. 获取代币池详细信息**
```bash
# 获取ETH池信息
curl http://localhost:5000/admin/pool-info/ethereum

# 获取BSC池信息
curl http://localhost:5000/admin/pool-info/bsc
```
**响应:**
```json
{
  "chain": "ethereum",
  "contract_address": "0x5FbDB2315678afecb367f032d93F642f64180aa3",
  "token_info": {
    "name": "CrossChain ETH Token",
    "symbol": "CCETH",
    "total_supply": "2000000000000000000000",
    "total_supply_formatted": "2000.00 CCETH"
  },
  "exchange_rate": {
    "rate": "1500000000000000000000",
    "formatted": "1 ETH = 1500000000000000000000 CCETH"
  },
  "balances": {
    "native_balance": "2000000000000000000",
    "native_balance_formatted": "2.0000 ETH"
  },
  "management": {
    "owner": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
    "manager": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8",
    "paused": false
  }
}
```

### **4. 获取账户详细信息**
```bash
# 获取Alice的完整账户信息
curl http://localhost:5000/admin/account-info/ethereum/0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC

# 获取Bob的完整账户信息
curl http://localhost:5000/admin/account-info/bsc/0x90F79bf6EB2c4f870365E785982E1f101E93b906
```
**响应:**
```json
{
  "chain": "ethereum",
  "address": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
  "balances": {
    "native": {
      "balance": "9998000000000000000000",
      "formatted": "9998.0000 ETH",
      "symbol": "ETH"
    },
    "token": {
      "balance": "1500000000000000000000",
      "formatted": "1500.0000 CCETH",
      "symbol": "CCETH"
    }
  }
}
```

## 🔄 **跨链交换API**

### **1. 发起跨链交换**
```bash
# ETH → BSC 跨链交换
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "ethereum",
    "target_chain": "bsc",
    "sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    "recipient": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
    "amount": "500000000000000000000"
  }'

# BSC → ETH 跨链交换
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "bsc",
    "target_chain": "ethereum",
    "sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    "recipient": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
    "amount": "400000000000000000000"
  }'
```
**响应:**
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "initiated",
  "source_chain": "ethereum",
  "target_chain": "bsc",
  "amount": "500000000000000000000",
  "hash_lock": "0xabcdef1234567890...",
  "time_lock": 12345,
  "source_tx_hash": "0xfedcba0987654321..."
}
```

### **2. 查询交换状态**
```bash
curl http://localhost:5000/cross-chain/status/0x1234567890abcdef...
```
**响应:**
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "completed",
  "source_chain": "ethereum",
  "target_chain": "bsc",
  "sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
  "recipient": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
  "amount": "500000000000000000000",
  "hash_lock": "0xabcdef1234567890...",
  "time_lock": 12345,
  "created_at": "2024-01-01T12:00:00Z",
  "source_tx_hash": "0xfedcba0987654321...",
  "target_tx_hash": "0x1357924680abcdef..."
}
```

### **3. 获取活跃交换**
```bash
curl http://localhost:5000/cross-chain/active
```
**响应:**
```json
{
  "active_swaps": [
    {
      "swap_id": "0x1234567890abcdef...",
      "status": "initiated",
      "source_chain": "ethereum",
      "target_chain": "bsc",
      "sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
      "recipient": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
      "amount": "500000000000000000000",
      "created_at": "2024-01-01T12:00:00Z"
    }
  ],
  "count": 1
}
```

## 🎨 **演示脚本**

### **1. 基础演示**
```bash
# 运行基础功能演示
npx hardhat run scripts/demo.js
```

### **2. 原子性演示**
```bash
# 运行真正原子性演示
npx hardhat run scripts/true-atomic-demo.js
```

### **3. 可视化演示**
```bash
# 运行可视化演示（包含余额、汇率等详细信息）
npx hardhat run scripts/visual-demo.js
```

### **4. 正确HTLC顺序演示**
```bash
# 运行正确HTLC顺序演示
npx hardhat run scripts/correct-atomic-demo.js
```

## 🧪 **测试命令**

### **1. 智能合约测试**
```bash
# 运行所有测试
npx hardhat test

# 运行特定测试文件
npx hardhat test test/CorrectHTLC.test.js

# 运行基础功能测试
npx hardhat test test/CrossChainTokenPool.test.js
```

### **2. Python后端测试**
```bash
# 运行Python测试
cd python && pytest tests/ -v

# 运行特定测试
cd python && pytest tests/test_cross_chain_coordinator.py -v
```

## 🔧 **常用工具命令**

### **1. 合约操作**
```bash
# 编译合约
npx hardhat compile

# 清理编译文件
npx hardhat clean

# 部署到不同网络
npx hardhat run scripts/deploy.js --network localhost
npx hardhat run scripts/deploy.js --network polygon
npx hardhat run scripts/deploy.js --network bsc
```

### **2. 网络操作**
```bash
# 启动本地网络
npx hardhat node

# 连接到Hardhat控制台
npx hardhat console --network localhost
```

## ❓ **常见问题**

### **1. API返回错误**
```bash
# 检查服务状态
curl http://localhost:5000/health

# 检查日志
cd python/src && python app.py
```

### **2. 交易失败**
```bash
# 检查账户余额
curl "http://localhost:5000/balance/ethereum/0x账户地址"

# 检查汇率设置
curl http://localhost:5000/admin/exchange-rate/ethereum
```

### **3. 合约部署失败**
```bash
# 检查网络连接
npx hardhat console --network localhost

# 重新编译
npx hardhat clean && npx hardhat compile
```

## 📝 **参数说明**

### **金额格式**
- 所有金额使用Wei单位 (1 ETH = 10^18 Wei)
- 示例: "1000000000000000000" = 1 token
- 示例: "500000000000000000000" = 500 tokens

### **地址格式**
- 使用完整的以太坊地址格式
- 示例: "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC"

### **链名称**
- 支持的链: "ethereum", "bsc"
- 区分大小写，必须使用小写

## 🔗 **相关链接**

- [项目GitHub仓库](#)
- [智能合约文档](#)
- [API详细文档](#)
- [部署指南](#)

---

**最后更新:** 2024-01-01  
**版本:** v1.0.0
