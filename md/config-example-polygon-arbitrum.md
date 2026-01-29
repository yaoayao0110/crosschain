# Polygon-Arbitrum 跨链配置示例

## 1. .env 配置
```bash
# Private keys
PRIVATE_KEY=your_private_key_here
MANAGER_PRIVATE_KEY=your_manager_private_key_here

# RPC URLs
POLYGON_RPC_URL=https://polygon-rpc.com
ARBITRUM_RPC_URL=https://arb1.arbitrum.io/rpc

# Contract Addresses (填入部署后的地址)
POLYGON_POOL_ADDRESS=
ARBITRUM_POOL_ADDRESS=

# Manager Configuration
MANAGER_ADDRESS=your_manager_address_here
DEFAULT_TIME_LOCK_BLOCKS=150
```

## 2. hardhat.config.js 网络配置
```javascript
networks: {
  polygon: {
    url: process.env.POLYGON_RPC_URL,
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 137,
    gasPrice: 30000000000 // 30 gwei
  },
  arbitrum: {
    url: process.env.ARBITRUM_RPC_URL,
    accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    chainId: 42161,
    gasPrice: 100000000 // 0.1 gwei
  }
}
```

## 3. Python config.py 链配置
```python
CHAINS: Dict[str, ChainConfig] = {
    'polygon': ChainConfig(
        name='polygon',
        rpc_url=os.getenv('POLYGON_RPC_URL'),
        chain_id=137,
        contract_address=os.getenv('POLYGON_POOL_ADDRESS', ''),
        native_symbol='MATIC',
        block_time=2,
        confirmation_blocks=5
    ),
    'arbitrum': ChainConfig(
        name='arbitrum',
        rpc_url=os.getenv('ARBITRUM_RPC_URL'),
        chain_id=42161,
        contract_address=os.getenv('ARBITRUM_POOL_ADDRESS', ''),
        native_symbol='ETH',
        block_time=1,
        confirmation_blocks=3
    )
}
```

## 4. 部署脚本参数配置
```javascript
// 在 deploy.js 的 getDeploymentParams 函数中添加
case "137": // Polygon Mainnet
  params.name = "CrossChain MATIC Token";
  params.symbol = "CCMATIC";
  params.exchangeRate = ethers.parseEther("2000"); // 1 MATIC = 2000 tokens
  params.defaultTimeLock = 150; // 约5分钟 (2秒/块)
  break;
  
case "42161": // Arbitrum Mainnet
  params.name = "CrossChain ARB Token";
  params.symbol = "CCARB";
  params.exchangeRate = ethers.parseEther("1800"); // 1 ETH = 1800 tokens
  params.defaultTimeLock = 200; // 约3.3分钟 (1秒/块)
  break;
```

## 5. 跨链协调器方法更新
```python
def initiate_polygon_to_arbitrum_swap(self, sender, recipient, matic_amount, time_lock_blocks=None):
    """Initiate MATIC to ETH cross-chain swap"""
    return self._initiate_cross_chain_swap(
        source_chain='polygon',
        target_chain='arbitrum',
        sender=sender,
        recipient=recipient,
        amount=matic_amount,
        time_lock_blocks=time_lock_blocks
    )

def initiate_arbitrum_to_polygon_swap(self, sender, recipient, eth_amount, time_lock_blocks=None):
    """Initiate ETH to MATIC cross-chain swap"""
    return self._initiate_cross_chain_swap(
        source_chain='arbitrum',
        target_chain='polygon',
        sender=sender,
        recipient=recipient,
        amount=eth_amount,
        time_lock_blocks=time_lock_blocks
    )
```

## 6. 部署命令
```bash
# 编译合约
npx hardhat compile

# 部署到 Polygon
npx hardhat run scripts/deploy.js --network polygon

# 部署到 Arbitrum
npx hardhat run scripts/deploy.js --network arbitrum

# 验证部署
npx hardhat verify --network polygon <合约地址> <构造函数参数>
npx hardhat verify --network arbitrum <合约地址> <构造函数参数>
```

## 7. API 使用示例
```bash
# 发起 MATIC → ETH 跨链
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "polygon",
    "target_chain": "arbitrum", 
    "sender": "0x...",
    "recipient": "0x...",
    "amount": "1000000000000000000"
  }'

# 发起 ETH → MATIC 跨链
curl -X POST http://localhost:5000/cross-chain/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "source_chain": "arbitrum",
    "target_chain": "polygon",
    "sender": "0x...", 
    "recipient": "0x...",
    "amount": "1000000000000000000"
  }'
```

## 8. 注意事项

### Gas 费用
- **Polygon**: 相对便宜，通常 30-50 gwei
- **Arbitrum**: 非常便宜，通常 0.1-1 gwei

### 确认时间
- **Polygon**: ~2秒/块，建议5个确认
- **Arbitrum**: ~1秒/块，建议3个确认

### 时间锁设置
- **Polygon**: 150块 ≈ 5分钟
- **Arbitrum**: 200块 ≈ 3.3分钟

### 代币符号
- **Polygon**: MATIC (原生代币)
- **Arbitrum**: ETH (原生代币)
