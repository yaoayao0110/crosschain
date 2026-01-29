/**
 * ETH到BTC跨链转移演示脚本
 * 展示使用Schnorr签名在BTC链上实现安全转移的完整流程
 * 
 * 流程：
 * 1. Alice在ETH链发起跨链转移（锁定CCETH）
 * 2. 公证人中继节点检测到ETH链事件
 * 3. 中继节点、BTC资金管理者、BTC接收用户使用Schnorr签名创建适配器签名
 * 4. Alice在ETH链揭示secret（销毁CCETH）
 * 5. 中继节点提取secret，完成BTC链上的Schnorr签名，释放BTC给接收用户
 */

const { ethers } = require("hardhat");

// 格式化显示函数
function formatBalance(balance) {
  return ethers.formatEther(balance);
}

function formatAddress(address) {
  return `${address.slice(0, 6)}...${address.slice(-4)}`;
}

function printSeparator(title) {
  console.log("\n" + "=".repeat(70));
  console.log(`  ${title}`);
  console.log("=".repeat(70));
}

function printSubSection(title) {
  console.log(`\n--- ${title} ---`);
}

async function main() {
  printSeparator("ETH到BTC跨链转移演示");

  // 获取账户
  const [owner, manager, alice] = await ethers.getSigners();
  
  // Bob是BTC接收者，在Python端处理
  const bobAddress = "0x90F79bf6EB2c4f870365E785982E1f101E93b906";

  console.log("👥 参与者信息:");
  console.log(`   Owner:   ${owner.address}`);
  console.log(`   Manager: ${manager.address} (ETH链管理者)`);
  console.log(`   Alice:   ${alice.address} (ETH链发送者)`);
  console.log(`   Bob:     ${bobAddress} (BTC链接收者)`);
  console.log(`   Relay Node: Python端中继节点 (公证人中继)`);
  console.log(`   BTC Manager: Python端BTC资金管理者`);

  printSeparator("第一步: 部署ETH链合约并初始化");

  const CrossChainTokenPool = await ethers.getContractFactory("CrossChainTokenPool");

  // 部署ETH池
  console.log("🚀 部署ETH链代币池...");
  const ethPool = await CrossChainTokenPool.deploy(
    "CrossChain ETH Token",
    "CCETH",
    manager.address,
    ethers.parseEther("1"), // 1 ETH = 1 CCETH
    50
  );
  await ethPool.waitForDeployment();
  const ethPoolAddress = await ethPool.getAddress();
  console.log(`   ETH池地址: ${ethPoolAddress}`);

  // 为Pool注入初始流动性
  console.log("\n🏦 初始化资金池储备...");
  await owner.sendTransaction({
    to: ethPoolAddress,
    value: ethers.parseEther("10")
  });
  console.log("✅ ETH池已注入10 ETH储备");

  // 显示初始状态
  const aliceInitialEth = await ethers.provider.getBalance(alice.address);
  const aliceInitialToken = await ethPool.balanceOf(alice.address);
  
  console.log("\n📊 初始账户状态:");
  console.log(`   Alice ETH余额: ${formatBalance(aliceInitialEth)} ETH`);
  console.log(`   Alice CCETH余额: ${formatBalance(aliceInitialToken)} CCETH`);

  printSeparator("第二步: Alice获取CCETH代币");

  console.log("💰 Alice在ETH链用2 ETH购买CCETH代币...");
  const aliceSwapTx = await ethPool.connect(alice).swapNativeForToken({
    value: ethers.parseEther("2")
  });
  await aliceSwapTx.wait();
  
  const aliceTokenBalance = await ethPool.balanceOf(alice.address);
  console.log(`   ✅ Alice现在持有: ${formatBalance(aliceTokenBalance)} CCETH`);

  printSeparator("第三步: Alice发起ETH到BTC跨链转移");

  // 生成HTLC参数
  const secret = ethers.randomBytes(32);
  const hashLock = ethers.keccak256(secret);
  const transferAmount = aliceTokenBalance;
  const timeLockBlocks = 50;

  console.log("🔐 跨链转移参数:");
  console.log(`   秘密: ${ethers.hexlify(secret)}`);
  console.log(`   哈希锁: ${hashLock}`);
  console.log(`   转移金额: ${formatBalance(transferAmount)} CCETH`);
  console.log(`   时间锁: ${timeLockBlocks} blocks`);
  console.log(`   转移方向: ETH链 → BTC链`);

  printSubSection("3.1 Alice在ETH链锁定CCETH");

  console.log(`📤 Alice要将${formatBalance(transferAmount)}个CCETH从ETH链转移到BTC链`);
  const initiateTx = await ethPool.connect(alice).initiateCrossChain(
    hashLock,
    bobAddress, // BTC接收者地址（占位符）
    transferAmount,
    timeLockBlocks
  );

  const receipt = await initiateTx.wait();
  const event = receipt.logs.find(log =>
    log.fragment && log.fragment.name === "CrossChainInitiated"
  );
  const swapId = event.args.swapId;

  console.log(`   ✅ 转移ID: ${swapId}`);
  console.log(`   ✅ 交易哈希: ${initiateTx.hash}`);
  console.log("   📝 状态: Alice的CCETH已锁定，等待跨链确认");

  const aliceTokenAfterLock = await ethPool.balanceOf(alice.address);
  const poolLockedTokens = await ethPool.balanceOf(ethPoolAddress);
  console.log(`   📊 Alice CCETH余额: ${formatBalance(aliceTokenAfterLock)}`);
  console.log(`   📊 Pool锁定CCETH: ${formatBalance(poolLockedTokens)}`);

  printSubSection("3.2 公证人中继节点检测到ETH链事件");

  console.log("🔍 中继节点监听ETH链事件...");
  console.log("   ✅ 检测到CrossChainInitiated事件");
  console.log(`   📋 事件详情:`);
  console.log(`      - Swap ID: ${swapId}`);
  console.log(`      - Hash Lock: ${hashLock}`);
  console.log(`      - 发送者: ${alice.address}`);
  console.log(`      - 接收者: ${bobAddress}`);
  console.log(`      - 金额: ${formatBalance(transferAmount)} CCETH`);

  console.log("\n🌉 中继节点开始协调BTC链上的Schnorr签名流程...");
  console.log("   📝 注意: 以下步骤在Python端执行，展示Schnorr签名流程");

  printSeparator("第四步: BTC链Schnorr签名流程（Python端）");

  console.log("🔐 Schnorr签名流程:");
  console.log("   1. 中继节点生成适配器签名 (R_relay, s'_relay)");
  console.log("   2. BTC资金管理者生成适配器签名 (R_manager, s'_manager)");
  console.log("   3. BTC接收用户验证适配器签名");
  console.log("   4. 在BTC链上创建锁定交易");
  
  console.log("\n💡 Schnorr适配器签名说明:");
  console.log("   - 适配器签名包含秘密t的信息，但不会泄露t");
  console.log("   - 只有知道t的人才能将适配器签名转换为有效签名");
  console.log("   - 一旦有效签名被广播，任何人都可以提取t");

  printSeparator("第五步: Alice确认转移（揭示secret）");

  console.log("🔓 Alice揭示秘密，确认完成跨链转移...");
  console.log(`   这将销毁ETH链上的${formatBalance(transferAmount)}个CCETH`);
  
  const completeTx = await ethPool.connect(alice).completeCrossChain(swapId, secret);
  await completeTx.wait();

  console.log("   ⚡ ETH链转移完成:");
  console.log(`     1. ETH链销毁${formatBalance(transferAmount)}个CCETH ✅`);
  console.log(`     2. SecretRevealed事件发出 ✅`);
  console.log(`     3. Secret: ${ethers.hexlify(secret)} ✅`);

  const aliceTokenFinal = await ethPool.balanceOf(alice.address);
  const poolTokenFinal = await ethPool.balanceOf(ethPoolAddress);
  const totalSupplyFinal = await ethPool.totalSupply();

  console.log("\n📊 ETH链最终状态:");
  console.log(`   Alice CCETH余额: ${formatBalance(aliceTokenFinal)}`);
  console.log(`   Pool CCETH余额: ${formatBalance(poolTokenFinal)}`);
  console.log(`   总供应量: ${formatBalance(totalSupplyFinal)} CCETH`);

  printSubSection("5.1 中继节点提取secret并完成BTC交易");

  console.log("🔍 中继节点检测到ETH链上的secret揭示...");
  console.log("   ✅ 提取secret成功");
  console.log("   🔐 使用secret完成BTC链上的Schnorr签名");
  console.log("   💰 释放BTC给接收用户");

  printSeparator("第六步: 完整流程总结");

  console.log("📈 ETH到BTC跨链转移流程统计:");
  console.log("┌─────────────────────────────────────────────────────────────┐");
  console.log("│                    完整流程对比                              │");
  console.log("├─────────────────────────────────────────────────────────────┤");
  console.log(`│ Alice ETH代币变化: -${formatBalance(transferAmount).padStart(8)} CCETH (转出)     │`);
  console.log(`│ Bob   BTC余额变化: +约0.1 BTC (获得，具体金额在Python端显示)  │`);
  console.log("├─────────────────────────────────────────────────────────────┤");
  console.log("│                    关键角色                                  │");
  console.log("├─────────────────────────────────────────────────────────────┤");
  console.log("│ ✅ Alice: ETH链发送者，发起跨链转移                        │");
  console.log("│ ✅ 公证人中继节点: 连接ETH链和BTC链的桥梁                  │");
  console.log("│ ✅ BTC资金管理者: 管理BTC资金池，参与Schnorr签名            │");
  console.log("│ ✅ Bob: BTC链接收者，接收跨链转移的BTC                     │");
  console.log("├─────────────────────────────────────────────────────────────┤");
  console.log("│                    安全机制                                  │");
  console.log("├─────────────────────────────────────────────────────────────┤");
  console.log("│ ✅ HTLC: ETH链上的哈希时间锁合约                            │");
  console.log("│ ✅ Schnorr签名: BTC链上的适配器签名机制                     │");
  console.log("│ ✅ 原子性保证: ETH链销毁 + BTC链释放同时完成                │");
  console.log("│ ✅ 公证人中继: 确保跨链流程的安全性和可靠性                │");
  console.log("└─────────────────────────────────────────────────────────────┘");

  console.log("\n💡 重要说明:");
  console.log("   1. BTC链上的实际转账和余额变化在Python端执行");
  console.log("   2. 运行Python演示脚本查看BTC链的详细状态");
  console.log("   3. Schnorr签名流程确保了BTC链上的安全转移");
  console.log("   4. 公证人中继节点是连接ETH链和BTC链的关键组件");

  printSeparator("演示完成");

  console.log("\n📝 下一步:");
  console.log("   运行Python脚本查看BTC链的详细状态:");
  console.log("   python python/src/eth_to_btc_demo.py");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("演示失败:", error);
    process.exit(1);
  });
