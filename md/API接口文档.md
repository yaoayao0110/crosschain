# 跨链代币池系统 API 接口文档

## 目录

1. [基础信息](#基础信息)
2. [通用说明](#通用说明)
3. [基础功能接口](#基础功能接口)
4. [跨链功能接口](#跨链功能接口)
5. [管理者功能接口](#管理者功能接口)
6. [数据类型定义](#数据类型定义)
7. [错误码说明](#错误码说明)
8. [前端集成示例](#前端集成示例)

---

## 基础信息

### API 基础地址

- **开发环境**: `http://localhost:5000`
- **生产环境**: 根据实际部署配置

### 请求格式

- **Content-Type**: `application/json`
- **请求方法**: `GET` / `POST`
- **响应格式**: JSON

### 跨域支持

API 已启用 CORS，支持跨域请求。

---

## 通用说明

### 金额单位

- 所有金额字段使用 **Wei** 单位（1 ETH = 10^18 Wei）
- 前端需要自行处理单位转换（使用 `ethers.parseUnits()` 和 `formatUnits()`）

### 链标识符

支持的链标识符：
- `ethereum`: 以太坊主网
- `bsc`: BSC 主网
- `sepolia`: Sepolia 测试网
- `bsc-testnet`: BSC 测试网

### 地址格式

- 所有地址使用标准的以太坊地址格式（0x 开头的 42 字符十六进制字符串）
- 地址校验由后端完成

### 时间戳

- 时间戳使用 Unix 时间戳（秒）

---

## 基础功能接口

### 1. 健康检查

检查 API 服务是否正常运行。

**接口地址**: `GET /health`

**请求参数**: 无

**响应示例**:
```json
{
  "status": "healthy",
  "message": "Cross-chain token pool API is running"
}
```

**状态码**: `200 OK`

---

### 2. 获取系统配置

获取系统支持的链配置和跨链参数。

**接口地址**: `GET /config`

**请求参数**: 无

**响应示例**:
```json
{
  "chains": {
    "ethereum": {
      "name": "ethereum",
      "chain_id": 1,
      "native_symbol": "ETH",
      "contract_address": "0x...",
      "block_time": 12
    },
    "bsc": {
      "name": "bsc",
      "chain_id": 56,
      "native_symbol": "BNB",
      "contract_address": "0x...",
      "block_time": 3
    }
  },
  "cross_chain": {
    "default_time_lock_blocks": 100,
    "max_swap_amount": "1000",
    "min_swap_amount": "1"
  }
}
```

**字段说明**:
- `chains`: 支持的链配置对象
  - `name`: 链名称
  - `chain_id`: 链 ID
  - `native_symbol`: 原生币符号
  - `contract_address`: 合约地址
  - `block_time`: 平均出块时间（秒）
- `cross_chain`: 跨链配置
  - `default_time_lock_blocks`: 默认时间锁区块数
  - `max_swap_amount`: 最大交换金额（代币数量）
  - `min_swap_amount`: 最小交换金额（代币数量）

**状态码**: `200 OK`

---

### 3. 查询余额

查询指定地址在指定链上的原生币和代币余额。

**接口地址**: `GET /balance/{chain}/{address}`

**路径参数**:
- `chain` (string, required): 链标识符
- `address` (string, required): 地址

**响应示例**:
```json
{
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "chain": "ethereum",
  "native_balance": "1000000000000000000",
  "token_balance": "5000000000000000000",
  "native_symbol": "ETH"
}
```

**字段说明**:
- `address`: 查询的地址
- `chain`: 链标识符
- `native_balance`: 原生币余额（Wei）
- `token_balance`: 代币余额（Wei）
- `native_symbol`: 原生币符号

**错误响应**:
- `400 Bad Request`: 不支持的链
- `500 Internal Server Error`: 查询失败

---

### 4. 构建原生币换代币交易

构建将原生币（ETH/BNB）兑换为代币的交易数据。

**接口地址**: `POST /swap/native-to-token`

**请求体**:
```json
{
  "chain": "ethereum",
  "amount": "1000000000000000000",
  "user_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
}
```

**字段说明**:
- `chain` (string, required): 链标识符
- `amount` (string, required): 原生币数量（Wei）
- `user_address` (string, required): 用户地址

**响应示例**:
```json
{
  "transaction": {
    "to": "0x...",
    "value": "1000000000000000000",
    "data": "0x...",
    "gas": 200000,
    "gasPrice": "20000000000",
    "chainId": 1
  },
  "message": "Transaction built successfully. Sign and send this transaction."
}
```

**使用说明**:
1. 前端获取交易数据后，使用用户钱包签名并发送
2. 交易数据中的 `value` 字段即为要兑换的原生币数量
3. 用户需要在钱包中确认交易

**错误响应**:
- `400 Bad Request`: 缺少必需字段或不支持的链
- `500 Internal Server Error`: 构建交易失败

---

### 5. 构建代币换原生币交易

构建将代币兑换为原生币（ETH/BNB）的交易数据。

**接口地址**: `POST /swap/token-to-native`

**请求体**:
```json
{
  "chain": "ethereum",
  "amount": "5000000000000000000",
  "user_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
}
```

**字段说明**:
- `chain` (string, required): 链标识符
- `amount` (string, required): 代币数量（Wei）
- `user_address` (string, required): 用户地址

**响应示例**:
```json
{
  "transaction": {
    "to": "0x...",
    "value": "0",
    "data": "0x...",
    "gas": 200000,
    "gasPrice": "20000000000",
    "chainId": 1
  },
  "message": "Transaction built successfully. Sign and send this transaction."
}
```

**使用说明**:
1. 前端获取交易数据后，使用用户钱包签名并发送
2. 交易数据中的 `value` 字段为 "0"（因为不发送原生币）
3. 代币数量通过 `data` 字段传递给合约

**错误响应**:
- `400 Bad Request`: 缺少必需字段或不支持的链
- `500 Internal Server Error`: 构建交易失败

---

## 跨链功能接口

### 6. 发起跨链交换

发起一个跨链代币交换请求。系统会自动生成密钥和哈希锁，并在源链锁定代币。

**接口地址**: `POST /cross-chain/initiate`

**请求体**:
```json
{
  "source_chain": "ethereum",
  "target_chain": "bsc",
  "sender": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "recipient": "0x8ba1f109551bD432803012645Hac136c22C9",
  "amount": "1000000000000000000",
  "time_lock_blocks": 100
}
```

**字段说明**:
- `source_chain` (string, required): 源链标识符
- `target_chain` (string, required): 目标链标识符
- `sender` (string, required): 发送者地址（源链）
- `recipient` (string, required): 接收者地址（目标链）
- `amount` (string, required): 交换的代币数量（Wei）
- `time_lock_blocks` (number, optional): 时间锁区块数，默认使用系统配置

**支持的交换方向**:
- `ethereum` → `bsc`
- `bsc` → `ethereum`

**响应示例**:
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "initiated",
  "source_chain": "ethereum",
  "target_chain": "bsc",
  "amount": "1000000000000000000",
  "hash_lock": "0xabcdef1234567890...",
  "time_lock": 100,
  "source_tx_hash": "0x...",
  "message": "Cross-chain swap initiated successfully"
}
```

**字段说明**:
- `swap_id`: 交换唯一标识符
- `status`: 交换状态（`initiated`）
- `source_chain`: 源链
- `target_chain`: 目标链
- `amount`: 交换金额
- `hash_lock`: 哈希锁（用于验证密钥）
- `time_lock`: 时间锁区块数
- `source_tx_hash`: 源链交易哈希

**流程说明**:
1. 后端自动生成随机密钥和对应的哈希锁
2. 在源链调用 `initiateCrossChain` 锁定代币
3. 等待管理者在目标链响应（自动完成）
4. 返回交换信息，前端可以轮询状态

**错误响应**:
- `400 Bad Request`: 缺少必需字段、不支持的链或不支持的交换方向
- `500 Internal Server Error`: 发起交换失败

---

### 7. 完成跨链交换

完成一个已发起的跨链交换。系统会揭示密钥，在源链销毁代币，在目标链释放代币。

**接口地址**: `POST /cross-chain/complete/{swap_id}`

**路径参数**:
- `swap_id` (string, required): 交换 ID

**请求体**: 无

**响应示例**:
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "completed",
  "target_tx_hash": "0x...",
  "message": "Cross-chain swap completed successfully"
}
```

**字段说明**:
- `swap_id`: 交换 ID
- `status`: 交换状态（`completed`）
- `target_tx_hash`: 目标链交易哈希

**流程说明**:
1. 后端使用存储的密钥调用源链的 `completeCrossChain`
2. 源链验证密钥并销毁锁定的代币
3. 后端监听事件，自动在目标链完成交换
4. 目标链释放代币给接收者

**前置条件**:
- 交换状态必须为 `initiated`
- 时间锁未过期
- 管理者已在目标链锁定代币

**错误响应**:
- `500 Internal Server Error`: 完成交换失败（可能已过期或未满足前置条件）

---

### 8. 退款跨链交换

在时间锁过期后，用户可以退款取回锁定的代币。

**接口地址**: `POST /cross-chain/refund/{swap_id}`

**路径参数**:
- `swap_id` (string, required): 交换 ID

**请求体**: 无

**响应示例**:
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "refunded",
  "message": "Cross-chain swap refunded successfully"
}
```

**字段说明**:
- `swap_id`: 交换 ID
- `status`: 交换状态（`refunded`）

**前置条件**:
- 交换状态必须为 `initiated`
- 时间锁已过期（当前区块号 > timeLock）

**错误响应**:
- `500 Internal Server Error`: 退款失败（可能时间锁未过期或交换状态不正确）

---

### 9. 查询跨链交换状态

查询指定跨链交换的详细状态信息。

**接口地址**: `GET /cross-chain/status/{swap_id}`

**路径参数**:
- `swap_id` (string, required): 交换 ID

**响应示例**:
```json
{
  "swap_id": "0x1234567890abcdef...",
  "status": "initiated",
  "source_chain": "ethereum",
  "target_chain": "bsc",
  "sender": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "recipient": "0x8ba1f109551bD432803012645Hac136c22C9",
  "amount": "1000000000000000000",
  "hash_lock": "0xabcdef1234567890...",
  "time_lock": 100,
  "created_at": 1699123456,
  "source_tx_hash": "0x...",
  "target_tx_hash": null
}
```

**字段说明**:
- `swap_id`: 交换 ID
- `status`: 交换状态（`initiated` | `completed` | `refunded` | `expired` | `failed`）
- `source_chain`: 源链
- `target_chain`: 目标链
- `sender`: 发送者地址
- `recipient`: 接收者地址
- `amount`: 交换金额
- `hash_lock`: 哈希锁
- `time_lock`: 时间锁区块数
- `created_at`: 创建时间戳（秒）
- `source_tx_hash`: 源链交易哈希
- `target_tx_hash`: 目标链交易哈希（完成前为 null）

**状态说明**:
- `initiated`: 已发起，等待完成或退款
- `completed`: 已完成
- `refunded`: 已退款
- `expired`: 已过期（时间锁到期但未完成）
- `failed`: 失败

**错误响应**:
- `404 Not Found`: 交换不存在
- `500 Internal Server Error`: 查询失败

---

### 10. 获取所有活跃交换

获取系统中所有活跃的跨链交换列表。

**接口地址**: `GET /cross-chain/active`

**请求参数**: 无

**响应示例**:
```json
{
  "active_swaps": [
    {
      "swap_id": "0x1234567890abcdef...",
      "status": "initiated",
      "source_chain": "ethereum",
      "target_chain": "bsc",
      "sender": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
      "recipient": "0x8ba1f109551bD432803012645Hac136c22C9",
      "amount": "1000000000000000000",
      "created_at": 1699123456
    }
  ],
  "count": 1
}
```

**字段说明**:
- `active_swaps`: 活跃交换数组
- `count`: 活跃交换数量

**使用场景**:
- 前端可以定期轮询此接口，显示用户的活跃交换列表
- 用于历史记录和状态监控

**状态码**: `200 OK`

---

## 管理者功能接口

### 11. 获取汇率

获取指定链的当前汇率（1 原生币 = X 代币）。

**接口地址**: `GET /admin/exchange-rate/{chain}`

**路径参数**:
- `chain` (string, required): 链标识符

**响应示例**:
```json
{
  "chain": "ethereum",
  "exchange_rate": "1000000000000000000",
  "exchange_rate_formatted": "1 ETH = 1000000000000000000 tokens",
  "native_symbol": "ETH"
}
```

**字段说明**:
- `chain`: 链标识符
- `exchange_rate`: 汇率（Wei 单位）
- `exchange_rate_formatted`: 格式化的汇率字符串
- `native_symbol`: 原生币符号

**错误响应**:
- `400 Bad Request`: 不支持的链
- `500 Internal Server Error`: 查询失败

---

### 12. 设置汇率

设置指定链的汇率（仅管理者）。

**接口地址**: `POST /admin/exchange-rate/{chain}`

**路径参数**:
- `chain` (string, required): 链标识符

**请求体**:
```json
{
  "new_rate": "2000000000000000000"
}
```

**字段说明**:
- `new_rate` (string, required): 新汇率（Wei 单位），必须大于 0

**响应示例**:
```json
{
  "success": true,
  "chain": "ethereum",
  "old_rate": "1000000000000000000",
  "new_rate": "2000000000000000000",
  "old_rate_formatted": "1 ETH = 1000000000000000000 tokens",
  "new_rate_formatted": "1 ETH = 2000000000000000000 tokens",
  "transaction_hash": "0x...",
  "block_number": 12345678
}
```

**字段说明**:
- `success`: 操作是否成功
- `chain`: 链标识符
- `old_rate`: 旧汇率
- `new_rate`: 新汇率
- `transaction_hash`: 交易哈希
- `block_number`: 交易所在区块号

**权限要求**: 需要管理者私钥配置

**错误响应**:
- `400 Bad Request`: 不支持的链、缺少参数或无效的汇率
- `500 Internal Server Error`: 设置失败

---

### 13. 获取池信息

获取代币池的详细信息。

**接口地址**: `GET /admin/pool-info/{chain}`

**路径参数**:
- `chain` (string, required): 链标识符

**响应示例**:
```json
{
  "chain": "ethereum",
  "contract_address": "0x...",
  "token_info": {
    "name": "CrossChain Token",
    "symbol": "CCT",
    "total_supply": "1000000000000000000000",
    "total_supply_formatted": "1000.00 CCT"
  },
  "exchange_rate": {
    "rate": "1000000000000000000",
    "formatted": "1 ETH = 1000000000000000000 CCT"
  },
  "balances": {
    "native_balance": "5000000000000000000",
    "native_balance_formatted": "5.0000 ETH"
  },
  "management": {
    "owner": "0x...",
    "manager": "0x...",
    "paused": false
  }
}
```

**字段说明**:
- `chain`: 链标识符
- `contract_address`: 合约地址
- `token_info`: 代币信息
  - `name`: 代币名称
  - `symbol`: 代币符号
  - `total_supply`: 总供应量（Wei）
  - `total_supply_formatted`: 格式化的总供应量
- `exchange_rate`: 汇率信息
- `balances`: 余额信息
  - `native_balance`: 原生币余额（Wei）
  - `native_balance_formatted`: 格式化的原生币余额
- `management`: 管理信息
  - `owner`: 合约所有者地址
  - `manager`: 管理者地址
  - `paused`: 是否暂停

**错误响应**:
- `400 Bad Request`: 不支持的链
- `500 Internal Server Error`: 查询失败

---

### 14. 获取账户信息

获取指定账户在指定链上的详细余额信息。

**接口地址**: `GET /admin/account-info/{chain}/{address}`

**路径参数**:
- `chain` (string, required): 链标识符
- `address` (string, required): 账户地址

**响应示例**:
```json
{
  "chain": "ethereum",
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "balances": {
    "native": {
      "balance": "1000000000000000000",
      "formatted": "1.0000 ETH",
      "symbol": "ETH"
    },
    "token": {
      "balance": "5000000000000000000",
      "formatted": "5.0000 CCT",
      "symbol": "CCT"
    }
  }
}
```

**字段说明**:
- `chain`: 链标识符
- `address`: 账户地址
- `balances`: 余额信息
  - `native`: 原生币余额
  - `token`: 代币余额

**错误响应**:
- `400 Bad Request`: 不支持的链
- `500 Internal Server Error`: 查询失败

---

## 数据类型定义

### SwapStatus（交换状态）

```typescript
interface SwapStatus {
  swap_id: string;              // 交换 ID
  status: 'initiated' | 'completed' | 'refunded' | 'expired' | 'failed';
  source_chain: string;         // 源链
  target_chain: string;         // 目标链
  sender: string;               // 发送者地址
  recipient: string;            // 接收者地址
  amount: string;               // 交换金额（Wei）
  hash_lock?: string;           // 哈希锁
  time_lock?: number;           // 时间锁区块数
  created_at?: number;          // 创建时间戳（秒）
  source_tx_hash?: string;      // 源链交易哈希
  target_tx_hash?: string;      // 目标链交易哈希
}
```

### Balance（余额）

```typescript
interface Balance {
  address: string;              // 地址
  chain: string;                // 链标识符
  native_balance: string;       // 原生币余额（Wei）
  token_balance: string;        // 代币余额（Wei）
  native_symbol: string;        // 原生币符号
}
```

### ChainConfig（链配置）

```typescript
interface ChainConfig {
  name: string;                 // 链名称
  chain_id: number;             // 链 ID
  native_symbol: string;        // 原生币符号
  contract_address: string;     // 合约地址
  block_time: number;           // 平均出块时间（秒）
}
```

### SwapRequest（交换请求）

```typescript
interface SwapRequest {
  source_chain: string;         // 源链
  target_chain: string;         // 目标链
  sender: string;               // 发送者地址
  recipient: string;            // 接收者地址
  amount: string;               // 交换金额（Wei）
  time_lock_blocks?: number;    // 时间锁区块数（可选）
}
```

---

## 错误码说明

### HTTP 状态码

- `200 OK`: 请求成功
- `400 Bad Request`: 请求参数错误
- `404 Not Found`: 资源不存在
- `500 Internal Server Error`: 服务器内部错误

### 错误响应格式

所有错误响应都遵循以下格式：

```json
{
  "error": "错误描述信息"
}
```

### 常见错误

1. **缺少必需字段**
   ```json
   {
     "error": "Missing field: chain"
   }
   ```

2. **不支持的链**
   ```json
   {
     "error": "Unsupported chain"
   }
   ```

3. **交换不存在**
   ```json
   {
     "error": "Swap not found"
   }
   ```

4. **交换失败**
   ```json
   {
     "error": "Failed to initiate cross-chain swap"
   }
   ```

---

## 前端集成示例

### 1. 初始化 API 客户端

```typescript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
```

### 2. 发起跨链交换

```typescript
async function initiateSwap() {
  try {
    const response = await api.post('/cross-chain/initiate', {
      source_chain: 'ethereum',
      target_chain: 'bsc',
      sender: '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
      recipient: '0x8ba1f109551bD432803012645Hac136c22C9',
      amount: ethers.parseEther('1').toString(), // 转换为 Wei
      time_lock_blocks: 100,
    });
    
    const swap = response.data;
    console.log('交换已发起:', swap.swap_id);
    console.log('状态:', swap.status);
    
    // 保存 swap_id 用于后续查询
    return swap;
  } catch (error) {
    console.error('发起交换失败:', error.response?.data?.error || error.message);
    throw error;
  }
}
```

### 3. 查询交换状态

```typescript
async function getSwapStatus(swapId: string) {
  try {
    const response = await api.get(`/cross-chain/status/${swapId}`);
    const swap = response.data;
    
    console.log('交换状态:', swap.status);
    console.log('源链交易:', swap.source_tx_hash);
    console.log('目标链交易:', swap.target_tx_hash);
    
    return swap;
  } catch (error) {
    if (error.response?.status === 404) {
      console.error('交换不存在');
    } else {
      console.error('查询失败:', error.response?.data?.error || error.message);
    }
    throw error;
  }
}
```

### 4. 完成跨链交换

```typescript
async function completeSwap(swapId: string) {
  try {
    const response = await api.post(`/cross-chain/complete/${swapId}`);
    const result = response.data;
    
    console.log('交换已完成:', result.status);
    console.log('目标链交易:', result.target_tx_hash);
    
    return result;
  } catch (error) {
    console.error('完成交换失败:', error.response?.data?.error || error.message);
    throw error;
  }
}
```

### 5. 轮询交换状态

```typescript
async function pollSwapStatus(swapId: string, onUpdate: (swap: SwapStatus) => void) {
  const pollInterval = 5000; // 5 秒轮询一次
  const maxAttempts = 60; // 最多轮询 5 分钟
  
  let attempts = 0;
  
  const poll = async () => {
    try {
      const swap = await getSwapStatus(swapId);
      onUpdate(swap);
      
      // 如果交换已完成或已退款，停止轮询
      if (swap.status === 'completed' || swap.status === 'refunded') {
        return;
      }
      
      attempts++;
      if (attempts < maxAttempts) {
        setTimeout(poll, pollInterval);
      }
    } catch (error) {
      console.error('轮询失败:', error);
      attempts++;
      if (attempts < maxAttempts) {
        setTimeout(poll, pollInterval);
      }
    }
  };
  
  poll();
}

// 使用示例
pollSwapStatus('0x1234...', (swap) => {
  console.log('交换状态更新:', swap.status);
  // 更新 UI
});
```

### 6. 获取用户余额

```typescript
import { ethers } from 'ethers';

async function getUserBalance(chain: string, address: string) {
  try {
    const response = await api.get(`/balance/${chain}/${address}`);
    const balance = response.data;
    
    // 转换为可读格式
    const nativeBalance = ethers.formatEther(balance.native_balance);
    const tokenBalance = ethers.formatEther(balance.token_balance);
    
    console.log(`原生币余额: ${nativeBalance} ${balance.native_symbol}`);
    console.log(`代币余额: ${tokenBalance}`);
    
    return {
      ...balance,
      nativeBalanceFormatted: nativeBalance,
      tokenBalanceFormatted: tokenBalance,
    };
  } catch (error) {
    console.error('查询余额失败:', error.response?.data?.error || error.message);
    throw error;
  }
}
```

### 7. 原生币换代币

```typescript
import { ethers } from 'ethers';

async function swapNativeToToken(chain: string, amount: string, userAddress: string) {
  try {
    // 1. 获取交易数据
    const response = await api.post('/swap/native-to-token', {
      chain,
      amount: ethers.parseEther(amount).toString(), // 转换为 Wei
      user_address: userAddress,
    });
    
    const { transaction } = response.data;
    
    // 2. 使用钱包签名并发送交易
    const provider = new ethers.BrowserProvider(window.ethereum);
    const signer = await provider.getSigner();
    
    const tx = await signer.sendTransaction(transaction);
    console.log('交易已发送:', tx.hash);
    
    // 3. 等待交易确认
    const receipt = await tx.wait();
    console.log('交易已确认:', receipt.blockNumber);
    
    return receipt;
  } catch (error) {
    console.error('交换失败:', error.response?.data?.error || error.message);
    throw error;
  }
}
```

### 8. 获取所有活跃交换

```typescript
async function getActiveSwaps() {
  try {
    const response = await api.get('/cross-chain/active');
    const { active_swaps, count } = response.data;
    
    console.log(`共有 ${count} 个活跃交换`);
    
    // 过滤当前用户的交换
    const userAddress = '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb';
    const userSwaps = active_swaps.filter(
      swap => swap.sender === userAddress || swap.recipient === userAddress
    );
    
    return userSwaps;
  } catch (error) {
    console.error('获取活跃交换失败:', error.response?.data?.error || error.message);
    throw error;
  }
}
```

### 9. 完整的跨链交换流程

```typescript
async function performCrossChainSwap(
  sourceChain: string,
  targetChain: string,
  recipient: string,
  amount: string
) {
  try {
    // 1. 获取用户地址
    const provider = new ethers.BrowserProvider(window.ethereum);
    const signer = await provider.getSigner();
    const sender = await signer.getAddress();
    
    // 2. 发起跨链交换
    console.log('发起跨链交换...');
    const swap = await initiateSwap({
      source_chain: sourceChain,
      target_chain: targetChain,
      sender,
      recipient,
      amount: ethers.parseEther(amount).toString(),
    });
    
    console.log('交换已发起，ID:', swap.swap_id);
    
    // 3. 轮询状态，等待管理者响应
    console.log('等待管理者响应...');
    await new Promise<void>((resolve) => {
      pollSwapStatus(swap.swap_id, (updatedSwap) => {
        if (updatedSwap.target_tx_hash) {
          console.log('管理者已响应，目标链交易:', updatedSwap.target_tx_hash);
          resolve();
        }
      });
    });
    
    // 4. 完成交换
    console.log('完成跨链交换...');
    const result = await completeSwap(swap.swap_id);
    console.log('交换已完成！', result);
    
    return result;
  } catch (error) {
    console.error('跨链交换失败:', error);
    throw error;
  }
}
```

---

## 注意事项

1. **金额单位**: 所有金额字段使用 Wei 单位，前端需要进行单位转换
2. **异步操作**: 跨链交换是异步过程，需要轮询状态或使用 WebSocket（如果支持）
3. **错误处理**: 所有 API 调用都应该包含错误处理逻辑
4. **交易确认**: 区块链交易需要等待确认，建议等待至少 3-5 个区块确认
5. **时间锁**: 跨链交换有时间锁限制，超时后可以退款
6. **Gas 费用**: 用户需要支付 Gas 费用，前端应该提示用户
7. **网络切换**: 跨链操作需要在不同的链上执行，前端需要引导用户切换网络

---

## 更新日志

- **v1.0.0** (2024-01-XX): 初始版本，包含所有基础功能和跨链功能接口

---

## 联系方式

如有问题或建议，请联系开发团队。
