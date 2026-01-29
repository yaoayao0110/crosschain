# ETH到BTC快速运行指南

## 🎯 一句话说明

需要**3个终端**，按顺序运行3个命令。

---

## 📋 运行步骤（按顺序）

### 1️⃣ 终端1：启动Hardhat节点
```bash
cd d:\crosschain-tokenpool
npx hardhat node
```
**保持这个窗口运行，不要关闭！**

---

### 2️⃣ 终端2：运行ETH链演示
```bash
cd d:\crosschain-tokenpool
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```
**等待脚本运行完成（会显示"演示完成"）**

---

### 3️⃣ 终端3：运行BTC链演示
```bash
cd d:\crosschain-tokenpool\python\src
.\run_eth_to_btc_demo.ps1
```

**如果PowerShell脚本不工作，用这个：**
```bash
cd d:\crosschain-tokenpool\python\src
python eth_to_btc_demo.py
```

---

## ✅ 成功标志

- **终端1**：显示账户列表，保持运行
- **终端2**：显示"演示完成"，ETH链操作成功
- **终端3**：显示"演示完成"，BTC链操作成功，Bob收到BTC

---

## ❌ 如果出错

### 错误1：连接失败
**解决：** 确保终端1的Hardhat节点正在运行

### 错误2：中文乱码
**解决：** 使用`run_eth_to_btc_demo.ps1`脚本，它会自动设置编码

### 错误3：找不到模块
**解决：** 运行 `pip install ecpy`

### 警告信息（可以忽略）
如果看到 `Failed to connect to bsc at https://bsc-dataseed1.binance.org/`，这是正常的！
- 这是配置加载时的警告
- 演示使用的是本地Hardhat节点，不需要连接真实的BSC网络
- 可以安全忽略这个警告

---

## 📝 完整命令（复制粘贴）

**终端1：**
```bash
cd d:\crosschain-tokenpool && npx hardhat node
```

**终端2：**
```bash
cd d:\crosschain-tokenpool && npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**终端3：**
```powershell
cd d:\crosschain-tokenpool\python\src && .\run_eth_to_btc_demo.ps1
```

---

就是这么简单！🎉
