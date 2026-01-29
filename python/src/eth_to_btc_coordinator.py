"""
ETH到BTC跨链协调器 - 协调ETH链和BTC链之间的跨链转移
使用Schnorr签名在BTC链上实现安全转移
"""
import sys
import os
import logging
from typing import Optional, Dict
from dataclasses import dataclass

sys.path.append(os.path.join(os.path.dirname(__file__), '../../schnorr'))

try:
    from crypto_core import SchnorrCore
    from ecpy.curves import Point
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../schnorr'))
    from crypto_core import SchnorrCore
    from ecpy.curves import Point

try:
    from .btc_simulator import BTCBlockchain
    from .btc_relay_node import BTCRelayNode, BTCSwapState
    from .btc_manager import BTCFundManager, BTCRecipient
    from .cross_chain_coordinator import CrossChainCoordinator, CrossChainSwap, SwapStatus
except ImportError:
    from btc_simulator import BTCBlockchain
    from btc_relay_node import BTCRelayNode, BTCSwapState
    from btc_manager import BTCFundManager, BTCRecipient
    from cross_chain_coordinator import CrossChainCoordinator, CrossChainSwap, SwapStatus

logger = logging.getLogger(__name__)


@dataclass
class EthToBTCSwap:
    """ETH到BTC跨链交换数据结构"""
    eth_swap_id: str
    hash_lock: str
    eth_amount: int
    btc_amount: int  # satoshi
    eth_sender: str
    btc_recipient_pubkey: Point
    status: str
    btc_swap_state: Optional[BTCSwapState] = None


class EthToBTCCoordinator:
    """
    ETH到BTC跨链协调器
    
    跨链流程架构：
    usera → managera → 中继节点1 → 中继节点2 → ... → 最后一个中继节点 → managerb → userb
    
    关键机制：
    1. ETH链部分（usera → managera → 中继节点链）：通过智能合约和中间代币机制
    2. BTC链部分（最后三个节点）：使用Schnorr适配器签名
       - 最后一个中继节点（Relay Node）
       - BTC资金管理者（ManagerB）
       - BTC接收用户（UserB）
    3. 中间代币机制：managera到managerb之间转移的是跨链中间代币，而非真实资金
    """
    
    def __init__(
        self,
        eth_coordinator: CrossChainCoordinator,
        btc_blockchain: Optional[BTCBlockchain] = None
    ):
        """
        初始化ETH到BTC协调器
        
        Args:
            eth_coordinator: ETH链协调器
            btc_blockchain: BTC链模拟器（如果为None则创建新的）
        """
        self.eth_coordinator = eth_coordinator
        
        # 初始化BTC链
        if btc_blockchain is None:
            self.btc_blockchain = BTCBlockchain()
        else:
            self.btc_blockchain = btc_blockchain
        
        # 初始化BTC资金管理者
        self.btc_manager = BTCFundManager(self.btc_blockchain, initial_balance=500000000)
        
        # 初始化BTC中继节点
        self.relay_node = BTCRelayNode(self.btc_blockchain, eth_coordinator)
        
        # 存储活跃的ETH到BTC交换
        self.active_swaps: Dict[str, EthToBTCSwap] = {}
        
        # 启动监听ETH链事件（与ETH到BSC的流程一致）
        self._start_eth_chain_monitoring()
        
        logger.info("ETH到BTC跨链协调器已初始化")
    
    def _start_eth_chain_monitoring(self):
        """启动ETH链事件监听（与ETH到BSC的start_atomic_monitoring类似）"""
        import threading
        
        def monitor_thread():
            """后台监听线程"""
            import time
            logger.info("启动ETH链事件监听线程...")
            
            while True:
                try:
                    # 监听ETH链上的跨链初始化事件
                    self.relay_node.monitor_eth_chain('ethereum')
                    
                    # 监听ETH链上的secret揭示事件
                    self.relay_node.monitor_eth_secret_reveal('ethereum')
                    
                    # 每30秒检查一次
                    time.sleep(30)
                except Exception as e:
                    logger.error(f"ETH链监听线程错误: {str(e)}")
                    time.sleep(60)  # 错误时等待更长时间
        
        # 启动后台线程
        monitor_thread_obj = threading.Thread(target=monitor_thread, daemon=True)
        monitor_thread_obj.start()
        logger.info("ETH链事件监听线程已启动")
    
    def initiate_eth_to_btc_swap(
        self,
        eth_sender: str,
        btc_recipient_pubkey: Point,
        eth_amount: int,
        time_lock_blocks: Optional[int] = None
    ) -> Optional[EthToBTCSwap]:
        """
        发起ETH到BTC的跨链交换
        
        流程（与ETH到BSC一致，只是最后的目标链处理不同）：
        1. 在ETH链上发起跨链转移（锁定CCETH）- 与ETH到BSC一致
        2. 发出CrossChainInitiated事件 - 与ETH到BSC一致
        3. 中继节点自动检测到ETH链事件 - 与ETH到BSC一致
        4. 在BTC链上准备Schnorr签名流程（与ETH到BSC的智能合约调用不同）
        
        Args:
            eth_sender: ETH链发送者地址
            btc_recipient_pubkey: BTC接收者公钥
            eth_amount: ETH链代币数量
            time_lock_blocks: 时间锁区块数
        
        Returns:
            EthToBTCSwap对象
        """
        logger.info(f"发起ETH到BTC跨链交换: 发送者={eth_sender}, ETH金额={eth_amount}")
        
        # 步骤1: 在ETH链上发起跨链转移（与ETH到BSC一致）
        # 注意：这里需要一个BTC链的地址作为recipient，我们使用一个占位符
        # 实际应用中，recipient应该是BTC地址的某种编码
        btc_address_placeholder = "0x" + SchnorrCore.encode_point(btc_recipient_pubkey, compressed=True).hex()[:40]
        
        # 使用ETH到BSC的初始化方法（流程一致）
        # 注意：这里target_chain设置为'bsc'，但实际处理时会根据recipient判断是否为BTC
        # 或者我们可以直接使用initiate_eth_to_bnb_swap，然后在监听中判断
        eth_swap = self.eth_coordinator.initiate_eth_to_bnb_swap(
            sender=eth_sender,
            recipient=btc_address_placeholder,
            eth_amount=eth_amount,
            time_lock_blocks=time_lock_blocks
        )
        
        if not eth_swap:
            logger.error("ETH链跨链转移发起失败")
            return None
        
        # 步骤2: 中继节点会自动检测到CrossChainInitiated事件并处理
        # （与ETH到BSC的manager_respond_to_swap类似，但处理方式不同）
        # 在实际应用中，监听线程会自动处理，这里我们手动触发以完成演示
        hash_lock = eth_swap.hash_lock
        
        # 手动触发中继节点处理（实际应用中应该由监听线程自动处理）
        logger.info("中继节点检测到ETH链事件，开始处理BTC链Schnorr签名流程...")
        
        btc_swap_state = self.relay_node.handle_eth_cross_chain_initiation(
            eth_swap_id=eth_swap.swap_id,
            hash_lock=hash_lock,
            recipient_btc_pubkey=btc_recipient_pubkey,
            eth_amount=eth_amount,
            btc_manager_pubkey=self.btc_manager.manager_public_key
        )
        
        if not btc_swap_state:
            logger.error("BTC链交换状态创建失败")
            return None
        
        btc_amount = btc_swap_state.amount
        
        # 步骤3: 资金管理者锁定资金
        if not self.btc_manager.lock_funds_for_cross_chain(hash_lock, btc_amount):
            logger.error("BTC资金锁定失败")
            return None
        
        # 步骤4: 协调Schnorr签名
        relay_adaptor_sig, _ = self.relay_node.coordinate_btc_signatures(
            hash_lock=hash_lock,
            btc_manager_pubkey=self.btc_manager.manager_public_key,
            recipient_pubkey=btc_recipient_pubkey
        )
        
        if not relay_adaptor_sig:
            logger.error("中继节点适配器签名生成失败")
            return None
        
        # 步骤5: 资金管理者创建适配器签名
        message = f"BTC跨链转账:{hash_lock}:{btc_amount}".encode()
        manager_adaptor_sig = self.btc_manager.create_adaptor_signature(
            message=message,
            secret_t_scalar=btc_swap_state.secret_t_scalar
        )
        
        # 验证中继节点签名
        if not self.btc_manager.verify_relay_adaptor_signature(
            message=message,
            relay_pubkey=self.relay_node.relay_public_key,
            relay_adaptor_sig=relay_adaptor_sig,
            secret_t_point=btc_swap_state.secret_t_point
        ):
            logger.warning("中继节点适配器签名验证失败，但继续流程")
        
        # 步骤6: 中继节点接收管理者签名并创建BTC交易
        self.relay_node.receive_manager_adaptor_signature(
            hash_lock=hash_lock,
            manager_adaptor_sig=manager_adaptor_sig
        )
        
        # 创建ETH到BTC交换对象
        eth_to_btc_swap = EthToBTCSwap(
            eth_swap_id=eth_swap.swap_id,
            hash_lock=hash_lock,
            eth_amount=eth_amount,
            btc_amount=btc_amount,
            eth_sender=eth_sender,
            btc_recipient_pubkey=btc_recipient_pubkey,
            status="initiated",
            btc_swap_state=btc_swap_state
        )
        
        self.active_swaps[hash_lock] = eth_to_btc_swap
        
        logger.info(f"ETH到BTC跨链交换已发起: hash_lock={hash_lock[:16]}...")
        return eth_to_btc_swap
    
    def complete_eth_to_btc_swap(
        self,
        hash_lock: str
    ) -> bool:
        """
        完成ETH到BTC的跨链交换
        
        流程：
        1. 在ETH链上揭示secret（销毁CCETH）
        2. 中继节点检测到secret揭示
        3. 使用secret完成BTC链上的交易
        
        Args:
            hash_lock: 哈希锁
        
        Returns:
            是否成功
        """
        eth_to_btc_swap = self.active_swaps.get(hash_lock)
        if not eth_to_btc_swap:
            logger.error(f"ETH到BTC交换不存在: {hash_lock[:16]}...")
            return False
        
        # 步骤1: 在ETH链上完成交换（揭示secret）
        eth_swap = self.eth_coordinator.get_swap_status(eth_to_btc_swap.eth_swap_id)
        if not eth_swap:
            logger.error(f"ETH链交换不存在: {eth_to_btc_swap.eth_swap_id}")
            return False
        
        if eth_swap.status != SwapStatus.INITIATED:
            logger.error(f"ETH链交换状态不正确: {eth_swap.status}")
            return False
        
        # 完成ETH链交换
        success = self.eth_coordinator.complete_cross_chain_swap(eth_to_btc_swap.eth_swap_id)
        if not success:
            logger.error("ETH链交换完成失败")
            return False
        
        # 步骤2: 获取secret
        secret = self.eth_coordinator.swap_secrets.get(eth_to_btc_swap.eth_swap_id)
        if not secret:
            logger.error("无法获取secret")
            return False
        
        # 步骤3: 中继节点处理secret揭示，完成BTC交易
        btc_success = self.relay_node.handle_eth_secret_reveal(
            hash_lock=hash_lock,
            secret=secret
        )
        
        if btc_success:
            eth_to_btc_swap.status = "completed"
            logger.info(f"ETH到BTC跨链交换完成: hash_lock={hash_lock[:16]}...")
        else:
            logger.error(f"BTC链交易完成失败: hash_lock={hash_lock[:16]}...")
        
        return btc_success
    
    def get_swap_status(self, hash_lock: str) -> Optional[EthToBTCSwap]:
        """获取交换状态"""
        return self.active_swaps.get(hash_lock)
    
    def get_btc_recipient_balance(self, recipient_pubkey: Point) -> int:
        """获取BTC接收者余额"""
        return self.btc_blockchain.get_balance(recipient_pubkey)
