# ETH到BTC跨链转移指南

## 📋 概述

本系统实现了ETH链到BTC链的跨链转移功能。由于BTC不支持复杂的智能合约，我们使用Schnorr适配器签名（Adaptor Signature）在BTC链上实现安全转移。

## 🔑 核心组件

### 1. 公证人中继节点（Relay Node）
- **作用**: 连接ETH链和BTC链的桥梁
- **功能**:
  - 监听ETH链上的跨链事件
  - 协调BTC链上的Schnorr签名流程
  - 提取ETH链上的secret并完成BTC交易

### 2. BTC资金管理者（BTC Fund Manager）
- **作用**: 管理BTC链上的资金池
- **功能**:
  - 锁定资金用于跨链交换
  - 生成Schnorr适配器签名
  - 验证中继节点的签名

### 3. BTC接收用户（BTC Recipient）
- **作用**: 接收跨链转移的BTC
- **功能**:
  - 监听BTC链上的交易
  - 验证适配器签名
  - 接收释放的BTC

## 🔐 Schnorr适配器签名机制

### 工作原理

1. **适配器签名生成**:
   - 中继节点和资金管理者分别生成适配器签名
   - 适配器签名包含秘密t的信息，但不会泄露t
   - 公式: `s' = (k + e*d + t) mod n`

2. **签名验证**:
   - 验证适配器签名的有效性
   - 检查: `s'*G == R + e*P + T`

3. **签名完成**:
   - 使用秘密t将适配器签名转换为有效签名
   - 公式: `s = (s' - t) mod n`

4. **秘密提取**:
   - 一旦有效签名被广播，任何人都可以提取t
   - 公式: `t = (s' - s) mod n`

## 🚀 使用流程

### 方法一：使用演示脚本（推荐）

#### 步骤1：运行ETH链演示脚本
```bash
# 在终端1：启动Hardhat节点
npx hardhat node

# 在终端2：运行ETH链演示脚本
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

#### 步骤2：运行Python端演示脚本
```bash
# 在终端3：运行BTC链演示脚本
cd python/src
python eth_to_btc_demo.py
```

### 方法二：使用API接口

#### 1. 发起ETH到BTC跨链转移

```bash
curl -X POST http://localhost:5000/cross-chain/eth-to-btc/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "eth_sender": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
    "btc_recipient_pubkey": "0x...",
    "eth_amount": "2000000000000000000",
    "time_lock_blocks": 50
  }'
```

**响应示例：**
```json
{
  "hash_lock": "0x...",
  "eth_swap_id": "0x...",
  "eth_amount": "2000000000000000000",
  "btc_amount": "10000000",
  "status": "initiated",
  "message": "ETH to BTC swap initiated successfully"
}
```

#### 2. 查询交换状态

```bash
curl http://localhost:5000/cross-chain/eth-to-btc/status/0x...
```

#### 3. 完成跨链交换

```bash
curl -X POST http://localhost:5000/cross-chain/eth-to-btc/complete/0x...
```

## 📊 完整流程说明

### ETH → BTC 跨链转移流程

1. **Alice在ETH链发起跨链转移**
   - Alice调用`initiateCrossChain()`，锁定CCETH代币
   - 生成哈希锁（hashLock）和时间锁（timeLock）
   - 发出`CrossChainInitiated`事件

2. **公证人中继节点检测事件**
   - 中继节点监听ETH链事件
   - 检测到`CrossChainInitiated`事件
   - 开始协调BTC链上的Schnorr签名流程

3. **BTC链Schnorr签名流程**
   - 中继节点生成适配器签名
   - BTC资金管理者锁定资金并生成适配器签名
   - 验证适配器签名的有效性
   - 在BTC链上创建锁定交易

4. **Alice确认转移**
   - Alice调用`completeCrossChain()`，揭示secret
   - ETH链上的CCETH被销毁
   - 发出`SecretRevealed`事件

5. **中继节点完成BTC交易**
   - 中继节点检测到secret揭示
   - 提取secret并使用它完成BTC链上的Schnorr签名
   - BTC被释放给接收用户

## 🔧 技术细节

### BTC链模拟器

BTC链模拟器（`btc_simulator.py`）提供了以下功能：
- 地址注册和余额管理
- 资金锁定机制
- Schnorr签名验证
- 适配器签名交易处理

### 密钥管理

- 使用secp256k1椭圆曲线
- 支持压缩和未压缩公钥格式
- 私钥安全存储（实际应用中应使用硬件钱包）

### 安全考虑

1. **原子性保证**: ETH链销毁和BTC链释放同时完成
2. **时间锁保护**: 防止资金永久锁定
3. **签名验证**: 确保只有授权方可以完成交易
4. **秘密提取**: 一旦交易完成，secret可以被提取用于其他用途

## 📝 文件结构

```
python/src/
├── btc_simulator.py          # BTC链模拟器
├── btc_relay_node.py         # 公证人中继节点
├── btc_manager.py            # BTC资金管理者和接收用户
├── eth_to_btc_coordinator.py # ETH到BTC跨链协调器
└── eth_to_btc_demo.py        # 演示脚本

scripts/
└── eth-to-btc-demo.js        # ETH链演示脚本

schnorr/
├── crypto_core.py           # Schnorr签名核心
├── wallet_agent.py          # 钱包代理
└── blockchain_sim.py         # 区块链模拟器
```

## ⚠️ 注意事项

1. **测试环境**: 当前实现使用模拟的BTC链，实际部署需要连接到真实的BTC网络
2. **密钥安全**: 生产环境中必须使用安全的密钥管理系统
3. **网络延迟**: 跨链转移可能受到网络延迟影响
4. **Gas费用**: ETH链上的操作需要支付Gas费用

## 🔗 相关文档

- [如何运行跨链转移](./如何运行跨链转移.md)
- [API使用指南](./API_Usage_Guide.md)
- [项目概览](./PROJECT_OVERVIEW.md)

## 📞 支持

如有问题或建议，请查看项目文档或联系开发团队。

---

**最后更新**: 2024-01-01  
**版本**: v1.0.0
