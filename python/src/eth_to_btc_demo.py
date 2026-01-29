"""
ETH到BTC跨链转移演示脚本（Python端）
展示Schnorr签名在BTC链上的完整流程，包括公证人中继节点的作用
"""
import sys
import os
import io
import logging

# 设置UTF-8编码以确保中文正确显示
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../schnorr'))

from eth_to_btc_coordinator import EthToBTCCoordinator
from btc_manager import BTCRecipient
from cross_chain_coordinator import CrossChainCoordinator
from crypto_core import SchnorrCore

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def print_separator(title):
    """打印分隔符"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_subsection(title):
    """打印子节标题"""
    print(f"\n--- {title} ---")


def format_satoshi(satoshi):
    """格式化satoshi为BTC"""
    return f"{satoshi / 1e8:.8f}"


def format_pubkey(pubkey):
    """格式化公钥"""
    encoded = SchnorrCore.encode_point(pubkey, compressed=True)
    return encoded.hex()[:16] + "..."


def main():
    """主演示函数"""
    print_separator("ETH到BTC跨链转移演示 - 完整流程")
    print("\n📋 跨链流程架构:")
    print("   usera → managera → 中继节点1 → 中继节点2 → ... → managerb → userb")
    print("\n💡 关键机制:")
    print("   - 合约链部分（ETH链）: 通过智能合约和中间代币机制")
    print("   - BTC链部分（最后三个节点）: 使用Schnorr适配器签名")
    print("   - 中间代币: managera到managerb之间转移的是跨链中间代币，而非真实资金")

    # 初始化协调器
    print("\n🔧 初始化系统组件...")
    eth_coordinator = CrossChainCoordinator()
    eth_to_btc_coordinator = EthToBTCCoordinator(eth_coordinator)

    # 创建BTC接收用户Bob
    btc_recipient = BTCRecipient(
        eth_to_btc_coordinator.btc_blockchain,
        name="Bob"
    )

    print("\n👥 完整跨链路径参与者:")
    print("   ETH链部分:")
    print(f"      - UserA (Alice): 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")
    print(f"      - ManagerA: ETH链资金管理者")
    print(f"      - 中继节点1: ETH链事件监听节点")
    print(f"      - 中继节点2: {format_pubkey(eth_to_btc_coordinator.relay_node.relay_public_key)} (最后一个中继节点)")
    print("   BTC链部分:")
    print(f"      - ManagerB (BTC资金管理者): {format_pubkey(eth_to_btc_coordinator.btc_manager.manager_public_key)}")
    print(f"      - UserB (Bob): {format_pubkey(btc_recipient.recipient_public_key)}")
    print("\n💡 重要说明:")
    print("   - 中继节点不持有BTC，只负责协调Schnorr签名流程")
    print("   - 中继节点负责在ETH链上销毁中间代币（转移到零地址）")
    print("   - ManagerB负责在BTC链上转账给UserB")
    print("   - 通过Schnorr适配器签名确保两件事的原子性")

    print_separator("第一步: ETH链部分 - UserA → ManagerA")
    
    print("\n📝 步骤1.1: UserA在ETH链上投入ETH，从ManagerA处兑换跨链中间代币（Token）")
    print("   💰 UserA投入: 2 ETH")
    print("   🪙 获得中间代币: 2 CCETH (CrossChain ETH Token)")
    print("   ✅ 这一步在ETH链智能合约中完成: swapNativeForToken()")
    
    print("\n📝 步骤1.2: ManagerA锁定Token，发起跨链转移")
    print("   🔒 ManagerA锁定: 2 CCETH")
    print("   📤 发起跨链转移: initiateCrossChain()")
    print("   🔐 使用HTLC机制: 哈希时间锁合约")
    print("   ✅ 发出CrossChainInitiated事件")

    print_separator("第二步: ETH链部分 - ManagerA → 中继节点1 → 中继节点2")
    
    print("\n📝 步骤2.1: 中继节点1检测到ETH链事件")
    print("   🔍 中继节点1监听ETH链事件...")
    print("   ✅ 检测到CrossChainInitiated事件")
    print("   📋 事件详情:")
    print("      - Hash Lock: 0xaaa...")
    print("      - 发送者: UserA")
    print("      - 金额: 2 CCETH")
    print("   💡 注意: 这里转移的是中间代币凭证，而非真实ETH资金")
    
    print("\n📝 步骤2.2: 中继节点1 → 中继节点2（路由转发）")
    print("   🔄 中继节点1将跨链请求转发给中继节点2")
    print("   📡 传递信息:")
    print("      - Hash Lock")
    print("      - 目标链: BTC")
    print("      - BTC接收者公钥")
    print("      - 金额信息")
    print("   ✅ 中继节点2收到跨链请求")

    print_separator("第三步: 检查初始余额")

    # 注意：中继节点不持有BTC，所以不检查中继节点的余额
    manager_balance = eth_to_btc_coordinator.btc_manager.get_balance()
    bob_balance = btc_recipient.get_balance()

    print("\n📊 BTC链初始余额:")
    print(f"   中继节点: 0 BTC (不持有BTC，只负责协调)")
    print(f"   BTC资金管理者: {format_satoshi(manager_balance)} BTC")
    print(f"   Bob (接收者): {format_satoshi(bob_balance)} BTC")

    print_separator("第四步: BTC链部分 - 中继节点2 → ManagerB → UserB")

    # 模拟ETH链上的跨链初始化（由中继节点2接收）
    print("\n📝 步骤4.1: 中继节点2（最后一个中继节点）处理跨链请求")
    print("   🔍 中继节点2收到来自中继节点1的跨链请求")
    print("   ✅ 检测到目标链是BTC，切换到Schnorr适配器签名流程")
    
    # 模拟参数（实际应用中从ETH链事件中获取）
    eth_sender = "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC"
    eth_amount = 2 * 10**18  # 2 CCETH
    hash_lock = "0x" + "a" * 64  # 模拟hash_lock

    print(f"\n📋 跨链请求详情:")
    print(f"   ETH链发送者: {eth_sender}")
    print(f"   中间代币金额: {eth_amount / 1e18:.2f} CCETH")
    print(f"   Hash Lock: {hash_lock[:16]}...")
    print(f"   目标链: BTC")
    print(f"   BTC接收者: Bob")

    print_separator("第五步: BTC链Schnorr适配器签名流程（最后三个节点）")

    print("\n🌉 中继节点开始协调BTC链上的Schnorr签名...")

    # 创建BTC交换状态（模拟）
    btc_swap_state = eth_to_btc_coordinator.relay_node.handle_eth_cross_chain_initiation(
        eth_swap_id="0x" + "b" * 64,
        hash_lock=hash_lock,
        recipient_btc_pubkey=btc_recipient.recipient_public_key,
        eth_amount=eth_amount,
        btc_manager_pubkey=eth_to_btc_coordinator.btc_manager.manager_public_key
    )

    if btc_swap_state:
        btc_amount = btc_swap_state.amount
        print(f"\n✅ BTC交换状态已创建:")
        print(f"   BTC金额: {format_satoshi(btc_amount)} BTC")
        print(f"   秘密点 T: {format_pubkey(btc_swap_state.secret_t_point)}")
        print(f"   聚合公钥: {format_pubkey(btc_swap_state.aggregated_pubkey)}")

    print("\n💡 最后三个节点协作:")
    print("   1. 最后一个中继节点（中继节点2）")
    print("   2. BTC资金管理者（ManagerB）")
    print("   3. BTC接收用户（UserB/Bob）")
    
    print_subsection("5.1 中继节点2生成适配器签名")

    relay_adaptor_sig, _ = eth_to_btc_coordinator.relay_node.coordinate_btc_signatures(
        hash_lock=hash_lock,
        btc_manager_pubkey=eth_to_btc_coordinator.btc_manager.manager_public_key,
        recipient_pubkey=btc_recipient.recipient_public_key
    )

    if relay_adaptor_sig:
        R_relay, s_prime_relay = relay_adaptor_sig
        print(f"   ✅ 中继节点适配器签名已生成:")
        print(f"      R.x: {hex(int(R_relay.x))[:20]}...")
        print(f"      s': {s_prime_relay}")

    print_subsection("5.2 ManagerB（BTC资金管理者）生成适配器签名")

    message = f"BTC跨链转账:{hash_lock}:{btc_amount}".encode()
    manager_adaptor_sig = eth_to_btc_coordinator.btc_manager.create_adaptor_signature(
        message=message,
        secret_t_scalar=btc_swap_state.secret_t_scalar
    )

    if manager_adaptor_sig:
        R_manager, s_prime_manager = manager_adaptor_sig
        print(f"   ✅ BTC资金管理者适配器签名已生成:")
        print(f"      R.x: {hex(int(R_manager.x))[:20]}...")
        print(f"      s': {s_prime_manager}")

    print_subsection("5.3 验证适配器签名")

    # 验证中继节点签名
    relay_valid = eth_to_btc_coordinator.btc_manager.verify_relay_adaptor_signature(
        message=message,
        relay_pubkey=eth_to_btc_coordinator.relay_node.relay_public_key,
        relay_adaptor_sig=relay_adaptor_sig,
        secret_t_point=btc_swap_state.secret_t_point
    )

    print(f"   中继节点适配器签名验证: {'✅ 通过' if relay_valid else '❌ 失败'}")

    # 验证管理者签名
    manager_valid = SchnorrCore.verify_adaptor(
        message,
        eth_to_btc_coordinator.btc_manager.manager_public_key,
        manager_adaptor_sig,
        btc_swap_state.secret_t_point
    )

    print(f"   BTC资金管理者适配器签名验证: {'✅ 通过' if manager_valid else '❌ 失败'}")

    print_subsection("5.4 创建BTC锁定交易")

    # 资金管理者锁定资金
    lock_success = eth_to_btc_coordinator.btc_manager.lock_funds_for_cross_chain(
        hash_lock=hash_lock,
        amount=btc_amount
    )

    if lock_success:
        print(f"   ✅ BTC资金已锁定: {format_satoshi(btc_amount)} BTC")

    # 中继节点接收管理者签名并创建交易
    eth_to_btc_coordinator.relay_node.receive_manager_adaptor_signature(
        hash_lock=hash_lock,
        manager_adaptor_sig=manager_adaptor_sig
    )

    print(f"   ✅ BTC锁定交易已创建")

    print_separator("第六步: ETH链部分 - UserA揭示secret")

    print("\n📝 步骤6.1: UserA在ETH链上揭示secret")
    print("   🔓 UserA调用completeCrossChain()揭示secret")
    print("   ⚡ ETH链操作:")
    print("      - 销毁UserA锁定的2 CCETH")
    print("      - 发出SecretRevealed事件")
    print("   ✅ SecretRevealed事件已发出")
    
    # 模拟secret（实际应用中从ETH链事件中提取）
    secret = "0x" + "c" * 64

    print(f"\n📋 Secret详情:")
    print(f"   Secret: {secret[:20]}...")
    print(f"   💡 这个secret用于解锁BTC链上的资金")

    print("\n📝 步骤6.2: 中继节点链传递secret")
    print("   🔄 中继节点1检测到SecretRevealed事件")
    print("   📡 中继节点1 → 中继节点2: 传递secret")
    print("   ✅ 中继节点2收到secret")

    print_separator("第七步: BTC链部分 - 中继节点2提取secret并完成BTC交易")

    print("\n📝 步骤7.1: 中继节点2提取secret")
    print("   🔍 中继节点2检测到ETH链上的secret揭示...")
    print("   ✅ 提取secret成功")
    print(f"   🔑 Secret: {secret[:20]}...")

    print("\n📝 步骤7.2: 完成BTC交易")
    # 完成BTC交易
    btc_success = eth_to_btc_coordinator.relay_node.handle_eth_secret_reveal(
        hash_lock=hash_lock,
        secret=secret
    )

    if btc_success:
        print("   ✅ BTC交易已完成")
        print("   💰 BTC已释放给UserB (Bob)")
        print("   🎉 跨链转移完成！")

    print_separator("第八步: 检查最终余额")

    # 注意：中继节点不持有BTC，所以不检查中继节点的余额
    manager_balance_final = eth_to_btc_coordinator.btc_manager.get_balance()
    bob_balance_final = btc_recipient.get_balance()

    print("\n📊 BTC链最终余额:")
    print(f"   中继节点: 0 BTC (不持有BTC，只负责协调)")
    print(f"   BTC资金管理者: {format_satoshi(manager_balance_final)} BTC")
    print(f"   Bob (接收者): {format_satoshi(bob_balance_final)} BTC")

    print("\n📈 余额变化:")
    print(f"   Bob余额变化: +{format_satoshi(bob_balance_final - bob_balance)} BTC")
    print(f"   管理者余额变化: {format_satoshi(manager_balance_final - manager_balance)} BTC")
    print(f"   中继节点余额变化: 0 BTC (不持有BTC)")
    
    print("\n💡 关键操作:")
    print("   ✅ ETH链: 中间代币已转移到零地址销毁")
    print("   ✅ BTC链: ManagerB已转账给UserB")
    print("   ✅ 原子性: 两件事通过Schnorr适配器签名同时完成")

    print_separator("完整流程总结")

    print("\n📋 ETH到BTC跨链转移完整流程:")
    print("┌─────────────────────────────────────────────────────────────┐")
    print("│                    完整跨链路径                              │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│ usera → managera → 中继节点1 → 中继节点2 → managerb → userb│")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│                    详细流程步骤                              │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│ ETH链部分:                                                  │")
    print("│ 1. ✅ UserA在ETH链投入ETH，从ManagerA处兑换中间代币(CCETH) │")
    print("│ 2. ✅ ManagerA锁定Token，发起跨链转移（HTLC）              │")
    print("│ 3. ✅ 中继节点1检测到ETH链事件                              │")
    print("│ 4. ✅ 中继节点1 → 中继节点2: 路由转发跨链请求              │")
    print("│ 5. ✅ UserA在ETH链揭示secret（销毁CCETH）                  │")
    print("│ 6. ✅ 中继节点1 → 中继节点2: 传递secret                    │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│ BTC链部分（最后三个节点）:                                   │")
    print("│ 7. ✅ 中继节点2协调BTC链Schnorr签名流程                     │")
    print("│ 8. ✅ ManagerB锁定BTC资金并生成适配器签名                   │")
    print("│ 9. ✅ 中继节点2提取secret，完成BTC交易                      │")
    print("│ 10. ✅ UserB收到BTC，完成跨链转移                           │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│                    关键角色                                  │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│ ✅ UserA: ETH链发送者，投入ETH兑换中间代币                 │")
    print("│ ✅ ManagerA: ETH链资金管理者，发行中间代币                 │")
    print("│ ✅ 中继节点1: ETH链事件监听，路由转发                       │")
    print("│ ✅ 中继节点2: 最后一个中继节点，协调BTC链流程              │")
    print("│    - 不持有BTC，只负责协调Schnorr签名                      │")
    print("│    - 负责在ETH链上销毁中间代币（转移到零地址）            │")
    print("│ ✅ ManagerB: BTC资金管理者，持有并转移BTC给UserB          │")
    print("│ ✅ UserB: BTC接收用户，接收跨链转移的BTC                   │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│                    关键机制                                  │")
    print("├─────────────────────────────────────────────────────────────┤")
    print("│ ✅ 中间代币: ManagerA到ManagerB之间转移的是中间代币凭证   │")
    print("│ ✅ HTLC: ETH链上的哈希时间锁合约                            │")
    print("│ ✅ Schnorr适配器签名: BTC链上的安全转移机制                │")
    print("│ ✅ 原子性保证: 通过Schnorr适配器签名确保同时完成：        │")
    print("│    - ETH链: 中间代币转移到零地址销毁                       │")
    print("│    - BTC链: ManagerB转账给UserB                           │")
    print("│ ✅ 中继节点角色: 不持有BTC，只协调签名和销毁中间代币      │")
    print("└─────────────────────────────────────────────────────────────┘")

    print("\n💡 Schnorr适配器签名说明:")
    print("   - 适配器签名包含秘密t的信息，但不会泄露t")
    print("   - 只有知道t的人才能将适配器签名转换为有效签名")
    print("   - 一旦有效签名被广播，任何人都可以提取t")
    print("   - 这确保了BTC链上的安全转移")

    print_separator("演示完成")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"演示失败: {e}", exc_info=True)
        sys.exit(1)
