# 跨链配置更改详细指南

本文档详细说明如何将跨链代币池从 ETH-BSC 更改为其他链对，以 Polygon-Arbitrum 为例。

## 📋 **更改清单**

### 需要修改的文件：
- [ ] `.env` - 环境变量配置
- [ ] `hardhat.config.js` - Hardhat网络配置
- [ ] `python/src/config.py` - Python后端配置
- [ ] `scripts/deploy.js` - 部署脚本参数
- [ ] `python/src/cross_chain_coordinator.py` - 跨链协调器方法
- [ ] `scripts/demo.js` - 演示脚本（可选）

## 🔧 **第一步：更新环境变量配置**

### 修改 `.env` 文件

```bash
# ===== 原配置 (ETH-BSC) =====
# ETH_RPC_URL=http://localhost:8545
# BSC_RPC_URL=http://localhost:8545
# ETH_POOL_ADDRESS=
# BSC_POOL_ADDRESS=

# ===== 新配置 (Polygon-Arbitrum) =====
# 私钥配置（使用您自己的私钥）
PRIVATE_KEY=your_private_key_here
MANAGER_PRIVATE_KEY=your_manager_private_key_here

# RPC URLs配置
POLYGON_RPC_URL=https://polygon-rpc.com
ARBITRUM_RPC_URL=https://arb1.arbitrum.io/rpc

# 测试网RPC（用于测试）
POLYGON_MUMBAI_RPC_URL=https://rpc-mumbai.maticvigil.com
ARBITRUM_GOERLI_RPC_URL=https://goerli-rollup.arbitrum.io/rpc

# 合约地址（部署后填入）
POLYGON_POOL_ADDRESS=
ARBITRUM_POOL_ADDRESS=

# 管理者配置
MANAGER_ADDRESS=your_manager_address_here
DEFAULT_TIME_LOCK_BLOCKS=150

# API Keys（用于合约验证）
POLYGONSCAN_API_KEY=your_polygonscan_api_key
ARBISCAN_API_KEY=your_arbiscan_api_key
```

## 🌐 **第二步：更新Hardhat网络配置**

### 修改 `hardhat.config.js`

在 `networks` 部分添加新的网络配置：

```javascript
networks: {
  // 保留本地测试网络
  hardhat: {
    chainId: 1337
  },
  
  // ===== 新增 Polygon 配置 =====
  polygon: {
    url: process.env.POLYGON_RPC_URL || "https://polygon-rpc.com",
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 137,
    gasPrice: 30000000000, // 30 gwei
    gas: 2100000,
    confirmations: 2,
    timeoutBlocks: 200
  },
  
  polygonMumbai: {
    url: process.env.POLYGON_MUMBAI_RPC_URL || "https://rpc-mumbai.maticvigil.com",
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 80001,
    gasPrice: 20000000000, // 20 gwei
    gas: 2100000
  },
  
  // ===== 新增 Arbitrum 配置 =====
  arbitrum: {
    url: process.env.ARBITRUM_RPC_URL || "https://arb1.arbitrum.io/rpc",
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 42161,
    gasPrice: 100000000, // 0.1 gwei
    gas: 2100000,
    confirmations: 1,
    timeoutBlocks: 200
  },
  
  arbitrumGoerli: {
    url: process.env.ARBITRUM_GOERLI_RPC_URL || "https://goerli-rollup.arbitrum.io/rpc",
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 421613,
    gasPrice: 100000000, // 0.1 gwei
    gas: 2100000
  }
},

// 更新 etherscan 配置用于合约验证
etherscan: {
  apiKey: {
    polygon: process.env.POLYGONSCAN_API_KEY,
    polygonMumbai: process.env.POLYGONSCAN_API_KEY,
    arbitrumOne: process.env.ARBISCAN_API_KEY,
    arbitrumGoerli: process.env.ARBISCAN_API_KEY
  }
}
```

## 🐍 **第三步：更新Python后端配置**

### 修改 `python/src/config.py`

找到 `CHAINS` 配置部分，替换为：

```python
# 更新链配置
CHAINS: Dict[str, ChainConfig] = {
    'polygon': ChainConfig(
        name='polygon',
        rpc_url=os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com'),
        chain_id=int(os.getenv('POLYGON_CHAIN_ID', '137')),
        contract_address=os.getenv('POLYGON_POOL_ADDRESS', ''),
        native_symbol='MATIC',
        block_time=2,  # Polygon 约2秒出块
        confirmation_blocks=5
    ),
    'arbitrum': ChainConfig(
        name='arbitrum',
        rpc_url=os.getenv('ARBITRUM_RPC_URL', 'https://arb1.arbitrum.io/rpc'),
        chain_id=int(os.getenv('ARBITRUM_CHAIN_ID', '42161')),
        contract_address=os.getenv('ARBITRUM_POOL_ADDRESS', ''),
        native_symbol='ETH',
        block_time=1,  # Arbitrum 约1秒出块
        confirmation_blocks=3
    )
}
```

## 📜 **第四步：更新部署脚本**

### 修改 `scripts/deploy.js`

在 `getDeploymentParams` 函数中添加新链的配置：

```javascript
function getDeploymentParams(chainId) {
  const params = {
    // 默认参数
    name: "CrossChain Token",
    symbol: "CCT",
    manager: process.env.MANAGER_ADDRESS || "0x0000000000000000000000000000000000000000",
    exchangeRate: ethers.parseEther("1000"),
    defaultTimeLock: 100
  };
  
  // 链特定参数
  switch (chainId.toString()) {
    // ===== Polygon 主网配置 =====
    case "137": // Polygon Mainnet
      params.name = "CrossChain MATIC Token";
      params.symbol = "CCMATIC";
      params.exchangeRate = ethers.parseEther("2000"); // 1 MATIC = 2000 tokens
      params.defaultTimeLock = 150; // 150块 ≈ 5分钟
      break;
      
    // ===== Arbitrum 主网配置 =====
    case "42161": // Arbitrum Mainnet
      params.name = "CrossChain ARB Token";
      params.symbol = "CCARB";
      params.exchangeRate = ethers.parseEther("1800"); // 1 ETH = 1800 tokens
      params.defaultTimeLock = 200; // 200块 ≈ 3.3分钟
      break;
      
    // ===== Polygon 测试网配置 =====
    case "80001": // Polygon Mumbai Testnet
      params.name = "CrossChain MATIC Token (Testnet)";
      params.symbol = "CCMATIC-T";
      params.exchangeRate = ethers.parseEther("1000");
      params.defaultTimeLock = 100;
      break;
      
    // ===== Arbitrum 测试网配置 =====
    case "421613": // Arbitrum Goerli Testnet
      params.name = "CrossChain ARB Token (Testnet)";
      params.symbol = "CCARB-T";
      params.exchangeRate = ethers.parseEther("1000");
      params.defaultTimeLock = 120;
      break;
      
    // 保留本地测试配置
    case "1337": // Hardhat local
      params.name = "CrossChain Token (Local)";
      params.symbol = "CCT-L";
      params.exchangeRate = ethers.parseEther("100");
      params.defaultTimeLock = 10;
      break;
  }
  
  return params;
}

// 更新 generateEnvVars 函数
function generateEnvVars(chainId, contractAddress) {
  const envVars = [];
  
  switch (chainId.toString()) {
    case "137":
      envVars.push(`POLYGON_POOL_ADDRESS=${contractAddress}`);
      break;
    case "42161":
      envVars.push(`ARBITRUM_POOL_ADDRESS=${contractAddress}`);
      break;
    case "80001":
      envVars.push(`POLYGON_MUMBAI_POOL_ADDRESS=${contractAddress}`);
      break;
    case "421613":
      envVars.push(`ARBITRUM_GOERLI_POOL_ADDRESS=${contractAddress}`);
      break;
    case "1337":
      envVars.push(`LOCAL_POOL_ADDRESS=${contractAddress}`);
      break;
  }
  
  if (envVars.length > 0) {
    console.log("\n=== Environment Variables ===");
    console.log("Add these to your .env file:");
    envVars.forEach(envVar => console.log(envVar));
  }
}
```

## 🔄 **第五步：更新跨链协调器**

### 修改 `python/src/cross_chain_coordinator.py`

添加新的跨链方法：

```python
def initiate_polygon_to_arbitrum_swap(
    self, 
    sender: str, 
    recipient: str, 
    matic_amount: int,
    time_lock_blocks: Optional[int] = None
) -> Optional[CrossChainSwap]:
    """Initiate Polygon to Arbitrum cross-chain swap"""
    return self._initiate_cross_chain_swap(
        source_chain='polygon',
        target_chain='arbitrum',
        sender=sender,
        recipient=recipient,
        amount=matic_amount,
        time_lock_blocks=time_lock_blocks
    )

def initiate_arbitrum_to_polygon_swap(
    self, 
    sender: str, 
    recipient: str, 
    eth_amount: int,
    time_lock_blocks: Optional[int] = None
) -> Optional[CrossChainSwap]:
    """Initiate Arbitrum to Polygon cross-chain swap"""
    return self._initiate_cross_chain_swap(
        source_chain='arbitrum',
        target_chain='polygon',
        sender=sender,
        recipient=recipient,
        amount=eth_amount,
        time_lock_blocks=time_lock_blocks
    )
```

### 更新 API 路由处理

在 `python/src/app.py` 的 `/cross-chain/initiate` 路由中：

```python
# 更新跨链方向判断
if source_chain == 'polygon' and target_chain == 'arbitrum':
    swap = cross_chain_coordinator.initiate_polygon_to_arbitrum_swap(
        sender, recipient, amount, time_lock_blocks
    )
elif source_chain == 'arbitrum' and target_chain == 'polygon':
    swap = cross_chain_coordinator.initiate_arbitrum_to_polygon_swap(
        sender, recipient, amount, time_lock_blocks
    )
else:
    return jsonify({'error': 'Unsupported swap direction'}), 400
```

## 🚀 **第六步：执行部署操作**

### 6.1 准备工作

1. **获取原生代币**
   ```bash
   # 确保您的账户在目标链上有足够的原生代币
   # Polygon: 需要 MATIC 用于 Gas 费
   # Arbitrum: 需要 ETH 用于 Gas 费
   ```

2. **获取RPC访问权限**
   ```bash
   # 推荐使用以下服务：
   # - Alchemy: https://www.alchemy.com/
   # - Infura: https://infura.io/
   # - QuickNode: https://www.quicknode.com/
   ```

### 6.2 编译和测试

```bash
# 1. 编译合约
npx hardhat compile

# 2. 运行测试确保代码正常
npx hardhat test

# 3. 验证配置
cd python/src
python -c "from config import config; print('Chains:', list(config.CHAINS.keys()))"
```

### 6.3 部署到测试网（推荐先测试）

```bash
# 部署到 Polygon Mumbai 测试网
npx hardhat run scripts/deploy.js --network polygonMumbai

# 部署到 Arbitrum Goerli 测试网
npx hardhat run scripts/deploy.js --network arbitrumGoerli
```

### 6.4 部署到主网

```bash
# 部署到 Polygon 主网
npx hardhat run scripts/deploy.js --network polygon

# 部署到 Arbitrum 主网
npx hardhat run scripts/deploy.js --network arbitrum
```

### 6.5 更新合约地址

部署完成后，将输出的合约地址添加到 `.env` 文件：

```bash
# 在 .env 文件中添加
POLYGON_POOL_ADDRESS=0x部署后的Polygon合约地址
ARBITRUM_POOL_ADDRESS=0x部署后的Arbitrum合约地址
```

## ✅ **第七步：验证和测试**

### 7.1 验证合约

```bash
# 验证 Polygon 合约
npx hardhat verify --network polygon <合约地址> \
  "CrossChain MATIC Token" "CCMATIC" <管理者地址> <汇率> <时间锁>

# 验证 Arbitrum 合约
npx hardhat verify --network arbitrum <合约地址> \
  "CrossChain ARB Token" "CCARB" <管理者地址> <汇率> <时间锁>
```

### 7.2 测试Python后端

```bash
# 1. 验证配置
cd python/src
python -c "from config import config; print('Config validation:', config.validate_config())"

# 2. 启动API服务
python app.py

# 3. 测试API接口
curl http://localhost:5000/config
curl http://localhost:5000/balance/polygon/0x你的地址
curl http://localhost:5000/balance/arbitrum/0x你的地址
```

### 7.3 测试跨链功能

```bash
# 测试 MATIC → ETH 跨链
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "polygon",
    "target_chain": "arbitrum",
    "sender": "0x你的发送地址",
    "recipient": "0x接收地址",
    "amount": "1000000000000000000"
  }'
```

## 📋 **第八步：更新文档和脚本（可选）**

### 8.1 更新演示脚本

如果需要更新 `scripts/demo.js`：

```javascript
// 更新合约部署部分
const polygonPool = await CrossChainTokenPool.deploy(
  "CrossChain MATIC Token",
  "CCMATIC",
  manager.address,
  ethers.parseEther("2000"),
  150
);

const arbitrumPool = await CrossChainTokenPool.deploy(
  "CrossChain ARB Token",
  "CCARB",
  manager.address,
  ethers.parseEther("1800"),
  200
);
```

### 8.2 更新README文档

更新 `README.md` 中的网络信息和使用示例。

## ⚠️ **重要注意事项**

### 安全提醒
- ✅ **先在测试网测试**: 确保所有功能正常后再部署主网
- ✅ **私钥安全**: 不要在代码中硬编码私钥
- ✅ **小额测试**: 主网部署后先用小额资金测试
- ✅ **合约验证**: 在区块链浏览器上验证合约源码

### 成本考虑
- **Polygon**: Gas费相对便宜，约 $0.01-0.1 per transaction
- **Arbitrum**: Gas费非常便宜，约 $0.001-0.01 per transaction
- **时间锁**: 根据链的出块时间合理设置

### 监控建议
- 设置合约事件监控
- 配置余额告警
- 监控跨链交易状态
- 建立故障恢复机制

## 🎯 **完成检查清单**

- [ ] 更新 `.env` 配置
- [ ] 更新 `hardhat.config.js` 网络配置
- [ ] 更新 `python/src/config.py` 链配置
- [ ] 更新 `scripts/deploy.js` 部署参数
- [ ] 更新跨链协调器方法
- [ ] 编译合约成功
- [ ] 部署到测试网成功
- [ ] 部署到主网成功
- [ ] 更新合约地址到 `.env`
- [ ] 验证合约源码
- [ ] 测试Python后端连接
- [ ] 测试API接口功能
- [ ] 测试跨链功能
- [ ] 更新相关文档

完成以上步骤后，您的跨链代币池就成功从 ETH-BSC 更改为 Polygon-Arbitrum 了！
