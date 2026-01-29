# ETH到BTC跨链转移 - 详细运行步骤

## 📌 重要说明

ETH到BTC的演示需要**3个终端窗口**同时运行：
1. **终端1**：运行Hardhat节点（区块链模拟器）
2. **终端2**：运行ETH链演示脚本（JavaScript）
3. **终端3**：运行BTC链演示脚本（Python）

---

## 🚀 第一步：打开3个终端窗口

打开3个PowerShell或命令提示符窗口，都切换到项目目录：
```bash
cd d:\crosschain-tokenpool
```

---

## 🚀 第二步：在终端1启动Hardhat节点

**在终端1中执行：**
```bash
npx hardhat node
```

**预期输出：**
```
Started HTTP and WebSocket JSON-RPC server at http://127.0.0.1:8545/
Accounts:
Account #0: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266 (10000 ETH)
...
```

**⚠️ 重要：这个终端窗口要保持运行，不要关闭！**

---

## 🚀 第三步：在终端2运行ETH链演示

**在终端2中执行：**
```bash
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**这个脚本会：**
- ✅ 部署ETH链合约
- ✅ Alice获取CCETH代币
- ✅ Alice发起ETH到BTC跨链转移
- ✅ 锁定CCETH代币
- ✅ 显示ETH链上的操作结果

**预期输出：**
```
======================================================================
  ETH到BTC跨链转移演示
======================================================================
👥 参与者信息:
   Owner:   0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
   Manager: 0x70997970C51812dc3A010C7d01b50e0d17dc79C8
   Alice:   0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC
   Bob:     0x90F79bf6EB2c4f870365E785982E1f101E93b906
...
```

**脚本运行完成后会自动结束。**

---

## 🚀 第四步：在终端3运行BTC链演示

**在终端3中，切换到Python目录：**
```bash
cd python\src
```

**然后选择以下三种方法之一运行：**

### 方法1：使用PowerShell脚本（最简单，推荐）⭐

```powershell
.\run_eth_to_btc_demo.ps1
```

### 方法2：使用批处理文件

```cmd
run_eth_to_btc_demo.bat
```

### 方法3：手动运行（如果上面两个不行）

```powershell
# 先设置编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null
$env:PYTHONIOENCODING='utf-8'

# 再运行Python脚本
python eth_to_btc_demo.py
```

**这个脚本会：**
- ✅ 初始化BTC链模拟器
- ✅ 创建公证人中继节点
- ✅ 创建BTC资金管理者
- ✅ 创建BTC接收用户（Bob）
- ✅ 模拟监听ETH链事件
- ✅ 协调Schnorr签名流程
- ✅ 完成BTC交易并释放资金

**预期输出：**
```
======================================================================
  ETH到BTC跨链转移演示 - Python端（BTC链）
======================================================================

🔧 初始化系统组件...

👥 BTC链参与者信息:
   中继节点公钥: 0394f3c701da93aa...
   BTC资金管理者公钥: 0344dbdb2c62d3df...
   Bob (接收者) 公钥: 02ef236e8eb781a3...
...
```

---

## 📊 完整流程说明

### 流程概览

```
ETH链（终端2）                    BTC链（终端3）
     │                                │
     │ 1. Alice发起跨链转移           │
     │    锁定CCETH                  │
     ├───────────────────────────────>│
     │                                │ 2. 中继节点检测到事件
     │                                │    开始Schnorr签名流程
     │                                │
     │ 3. Alice揭示secret             │
     │    销毁CCETH                  │
     ├───────────────────────────────>│
     │                                │ 4. 中继节点提取secret
     │                                │    完成BTC交易
     │                                │    释放BTC给Bob
```

### 详细步骤

1. **ETH链操作（终端2）**
   - Alice用2 ETH兑换2个CCETH代币
   - Alice发起跨链转移，锁定2个CCETH
   - 生成hashLock和secret
   - Alice揭示secret，销毁CCETH

2. **BTC链操作（终端3）**
   - 中继节点检测到ETH链的跨链事件
   - 中继节点和BTC资金管理者生成Schnorr适配器签名
   - 锁定BTC资金
   - 当检测到secret揭示时，完成BTC交易
   - 释放BTC给Bob

---

## ✅ 检查是否成功

### ETH链成功标志（终端2）
- ✅ 看到"演示完成"
- ✅ Alice的CCETH余额变为0
- ✅ 总供应量减少

### BTC链成功标志（终端3）
- ✅ 看到"演示完成"
- ✅ Bob的BTC余额增加
- ✅ 看到"Schnorr签名流程"相关信息
- ✅ 看到"BTC交易完成"

---

## ❌ 常见问题

### Q1: 终端2报错"connect ECONNREFUSED"
**原因：** Hardhat节点没有运行  
**解决：** 确保终端1中的`npx hardhat node`正在运行

### Q2: 终端3中文显示乱码
**原因：** PowerShell编码设置问题  
**解决：** 使用方法1的PowerShell脚本，它会自动设置编码

### Q3: 终端3报错"ModuleNotFoundError: No module named 'ecpy'"
**原因：** 缺少Python依赖  
**解决：** 运行 `pip install ecpy`

### Q4: 终端3报错"ImportError"
**原因：** Python路径问题  
**解决：** 确保在`python\src`目录下运行脚本

---

## 🎯 快速检查清单

运行前检查：
- [ ] 已安装Node.js依赖：`npm install`
- [ ] 已安装Python依赖：`pip install -r python/requirements.txt`
- [ ] 已安装ecpy：`pip install ecpy`
- [ ] 3个终端窗口已打开
- [ ] 都在项目目录下

运行中检查：
- [ ] 终端1：Hardhat节点正在运行（显示账户列表）
- [ ] 终端2：ETH链脚本运行完成（显示"演示完成"）
- [ ] 终端3：BTC链脚本运行完成（显示"演示完成"）

---

## 📝 演示要点

### 关键概念

1. **公证人中继节点**
   - 连接ETH链和BTC链的桥梁
   - 监听ETH链事件
   - 协调BTC链的Schnorr签名流程

2. **Schnorr适配器签名**
   - 适配器签名包含秘密信息但不泄露
   - 只有知道秘密的人才能完成签名
   - 确保BTC链上的安全转移

3. **三方协调**
   - 中继节点：协调流程
   - BTC资金管理者：管理资金池
   - BTC接收用户：接收资金

---

## 🔗 相关文件

- ETH链脚本：`scripts/eth-to-btc-demo.js`
- BTC链脚本：`python/src/eth_to_btc_demo.py`
- 启动脚本：`python/src/run_eth_to_btc_demo.ps1`
- 启动脚本：`python/src/run_eth_to_btc_demo.bat`

---

**最后更新**: 2026-01-29
