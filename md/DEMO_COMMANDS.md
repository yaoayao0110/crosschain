# 跨链转移演示命令清单

## ETH到BSC跨链转移演示

### 快速演示（推荐）

**终端1：启动Hardhat节点**
```bash
npx hardhat node
```

**终端2：运行可视化演示**
```bash
npx hardhat run scripts/visual-demo.js --network localhost
```

---

## ETH到BTC跨链转移演示

### 完整演示流程（需要3个终端）

**终端1：启动Hardhat节点**
```bash
npx hardhat node
```

**终端2：运行ETH链演示（JavaScript）**
```bash
npx hardhat run scripts/eth-to-btc-demo.js --network localhost
```

**终端3：运行BTC链演示（Python）**

**方法1：使用PowerShell脚本（推荐）**
```powershell
cd d:\crosschain-tokenpool\python\src
.\run_eth_to_btc_demo.ps1
```

**方法2：使用批处理文件**
```cmd
cd d:\crosschain-tokenpool\python\src
run_eth_to_btc_demo.bat
```

**方法3：手动设置编码**
```powershell
cd d:\crosschain-tokenpool\python\src
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null
$env:PYTHONIOENCODING='utf-8'
python eth_to_btc_demo.py
```

---

## 演示对比

| 项目 | ETH到BSC | ETH到BTC |
|------|----------|----------|
| 终端数量 | 2个 | 3个 |
| ETH链脚本 | visual-demo.js | eth-to-btc-demo.js |
| 目标链脚本 | 无（智能合约自动处理） | eth_to_btc_demo.py |
| 安全机制 | HTLC智能合约 | Schnorr适配器签名 |
| 中继节点 | 不需要 | 需要 |

---

## 注意事项

1. Hardhat节点必须在终端1中保持运行
2. ETH到BTC演示需要设置UTF-8编码以正确显示中文
3. 确保所有依赖已安装：`npm install` 和 `pip install -r python/requirements.txt`
