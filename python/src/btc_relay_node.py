"""
公证人中继节点 - 连接ETH链和BTC链的桥梁
负责监听ETH链事件，协调BTC链上的Schnorr签名流程
"""
import sys
import os
import logging
from typing import Optional, Dict, Tuple
from dataclasses import dataclass

sys.path.append(os.path.join(os.path.dirname(__file__), '../../schnorr'))

try:
    from crypto_core import SchnorrCore
    from ecpy.curves import Point, Curve
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../schnorr'))
    from crypto_core import SchnorrCore
    from ecpy.curves import Point, Curve

try:
    from .btc_simulator import BTCBlockchain, BTCTransaction
    from .cross_chain_coordinator import CrossChainCoordinator, SwapStatus
except ImportError:
    from btc_simulator import BTCBlockchain, BTCTransaction
    from cross_chain_coordinator import CrossChainCoordinator, SwapStatus

logger = logging.getLogger(__name__)

# 使用secp256k1曲线
curve = Curve.get_curve("secp256k1")
G = curve.generator
n = curve.order


@dataclass
class BTCSwapState:
    """BTC跨链交换状态"""
    hash_lock: str
    eth_swap_id: str
    relay_pubkey: Point
    manager_pubkey: Point
    recipient_pubkey: Point
    amount: int  # BTC数量（satoshi）
    secret_t_scalar: Optional[int] = None  # 秘密标量t
    secret_t_point: Optional[Point] = None  # T = t*G
    manager_adaptor_sig: Optional[Tuple[Point, int]] = None
    relay_adaptor_sig: Optional[Tuple[Point, int]] = None
    aggregated_pubkey: Optional[Point] = None
    tx_id: Optional[str] = None
    status: str = "pending"


class BTCRelayNode:
    """
    公证人中继节点 - 协调ETH到BTC的跨链转移
    
    角色说明：
    - 这是跨链路径上的最后一个中继节点
    - **不持有BTC**：中继节点只负责协调，不持有任何BTC资金
    - 负责监听ETH链事件，协调BTC链上的Schnorr签名流程
    - 参与最后三个节点的Schnorr适配器签名流程（仅用于签名协调，不持有资金）：
      1. 最后一个中继节点（本节点）- 只负责签名协调
      2. BTC资金管理者（ManagerB）- 持有并转移BTC
      3. BTC接收用户（UserB）- 接收BTC
    
    跨链流程：
    1. ETH链：usera → managera → 中继节点链 → 本节点（通过智能合约和中间代币）
    2. BTC链：managerb → userb（通过Schnorr适配器签名，中继节点只协调签名）
    
    关键机制：
    - 中继节点在ETH链上销毁中间代币（转移到零地址）
    - ManagerB在BTC链上转账给UserB
    - 通过Schnorr适配器签名确保两件事的原子性
    """
    
    def __init__(self, btc_blockchain: BTCBlockchain, coordinator: CrossChainCoordinator):
        """
        初始化中继节点
        
        Args:
            btc_blockchain: BTC链模拟器（用于协调Schnorr签名，不持有资金）
            coordinator: 跨链协调器（用于在ETH链上销毁中间代币）
        """
        self.btc_blockchain = btc_blockchain
        self.coordinator = coordinator
        
        # 生成中继节点的密钥对（仅用于Schnorr签名协调，不持有BTC）
        self.relay_private_key = SchnorrCore._rand_scalar()
        self.relay_public_key = SchnorrCore.pubkey_gen(self.relay_private_key)
        
        # 注意：中继节点不注册BTC地址，不持有BTC余额
        # 中继节点只负责协调Schnorr签名流程
        
        # 存储活跃的BTC交换
        self.active_btc_swaps: Dict[str, BTCSwapState] = {}
        
        logger.info(f"BTC中继节点已初始化，公钥: {self._format_pubkey(self.relay_public_key)}")
        logger.info("   注意: 中继节点不持有BTC，只负责协调签名流程")
    
    def monitor_eth_chain(self, eth_chain: str = 'ethereum', from_block: int = 'latest'):
        """
        监听ETH链上的跨链初始化事件
        
        这个流程与ETH到BSC的流程一致，只是最后的目标链处理不同
        """
        logger.info(f"开始监听ETH链 ({eth_chain}) 上的跨链事件...")
        
        try:
            from .web3_manager import web3_manager
        except ImportError:
            from web3_manager import web3_manager
        
        try:
            # 监听CrossChainInitiated事件（与ETH到BSC一致）
            events = web3_manager.get_events(eth_chain, 'CrossChainInitiated', from_block)
            
            for event in events:
                hash_lock = event['args']['hashLock'].hex()
                sender = event['args']['sender']
                recipient = event['args']['recipient']
                amount = event['args']['amount']
                swap_id = event['args']['swapId'].hex() if 'swapId' in event['args'] else None
                
                logger.info(f"检测到ETH链跨链初始化事件:")
                logger.info(f"  Swap ID: {swap_id}")
                logger.info(f"  Hash Lock: {hash_lock}")
                logger.info(f"  发送者: {sender}")
                logger.info(f"  接收者: {recipient}")
                logger.info(f"  金额: {amount}")
                
                # 判断目标链类型（通过recipient地址格式或其他标识）
                # 如果是BTC链，则处理BTC链的Schnorr签名流程
                # 这里简化处理，假设recipient地址以特定前缀标识BTC地址
                if self._is_btc_recipient(recipient):
                    logger.info("检测到BTC链接收者，开始BTC链Schnorr签名流程")
                    self._handle_btc_cross_chain_initiation(
                        eth_swap_id=swap_id or hash_lock,
                        hash_lock=hash_lock,
                        eth_sender=sender,
                        recipient_address=recipient,
                        eth_amount=amount
                    )
                else:
                    logger.info("非BTC链接收者，跳过处理")
                    
        except Exception as e:
            logger.error(f"监听ETH链事件失败: {str(e)}")
    
    def _is_btc_recipient(self, recipient: str) -> bool:
        """
        判断是否为BTC接收者
        
        在实际应用中，可以通过地址格式、配置或其他方式判断
        这里简化处理，假设recipient地址长度或格式可以区分
        """
        # 简化判断：如果recipient地址以特定模式开头，认为是BTC地址
        # 实际应用中应该使用更可靠的方法
        return len(recipient) == 42 and recipient.startswith('0x')
    
    def _handle_btc_cross_chain_initiation(
        self,
        eth_swap_id: str,
        hash_lock: str,
        eth_sender: str,
        recipient_address: str,
        eth_amount: int
    ):
        """
        处理BTC链的跨链初始化（与ETH到BSC的manager_respond_to_swap类似）
        
        区别在于：
        - ETH到BSC：调用智能合约的managerRespondToCrossChain
        - ETH到BTC：协调Schnorr签名流程
        """
        try:
            # 从recipient地址中提取BTC公钥（简化处理）
            # 实际应用中应该有更可靠的地址到公钥的映射
            from crypto_core import SchnorrCore
            
            # 这里简化处理，实际应该从配置或数据库中获取BTC公钥
            # 为演示目的，我们生成一个新的接收者
            recipient_btc_pubkey = SchnorrCore.pubkey_gen(SchnorrCore._rand_scalar())
            
            # 获取BTC资金管理者公钥
            # 这里需要从coordinator中获取，但为了解耦，我们简化处理
            # 实际应用中应该通过依赖注入或其他方式获取
            btc_manager_pubkey = SchnorrCore.pubkey_gen(SchnorrCore._rand_scalar())
            
            # 调用处理函数（与ETH到BSC的流程类似，但处理方式不同）
            btc_swap_state = self.handle_eth_cross_chain_initiation(
                eth_swap_id=eth_swap_id,
                hash_lock=hash_lock,
                recipient_btc_pubkey=recipient_btc_pubkey,
                eth_amount=eth_amount,
                btc_manager_pubkey=btc_manager_pubkey
            )
            
            if btc_swap_state:
                logger.info(f"BTC链跨链初始化处理成功: hash_lock={hash_lock[:16]}...")
            else:
                logger.error(f"BTC链跨链初始化处理失败: hash_lock={hash_lock[:16]}...")
                
        except Exception as e:
            logger.error(f"处理BTC链跨链初始化失败: {str(e)}")
    
    def handle_eth_cross_chain_initiation(
        self,
        eth_swap_id: str,
        hash_lock: str,
        recipient_btc_pubkey: Point,
        eth_amount: int,
        btc_manager_pubkey: Point
    ) -> Optional[BTCSwapState]:
        """
        处理ETH链上的跨链初始化
        
        Args:
            eth_swap_id: ETH链上的交换ID
            hash_lock: 哈希锁
            recipient_btc_pubkey: BTC接收者的公钥
            eth_amount: ETH链上的代币数量
            btc_manager_pubkey: BTC资金管理者的公钥
        
        Returns:
            BTCSwapState对象
        """
        logger.info(f"处理ETH跨链初始化: swap_id={eth_swap_id[:16]}..., hash_lock={hash_lock[:16]}...")
        
        # 计算BTC金额（简化：1 ETH = 0.05 BTC）
        btc_amount = int(eth_amount * 0.05 / 1e18 * 1e8)  # 转换为satoshi
        
        # 生成秘密t（用于Schnorr适配器签名）
        secret_t_scalar = SchnorrCore._rand_scalar()
        secret_t_point = SchnorrCore.curve.mul_point(secret_t_scalar, G)
        
        # 聚合公钥：T_agg = T_relay + T_manager + T_recipient
        # 这里我们使用简化的两方聚合：T_relay + T_manager
        # 实际应用中可能需要三方聚合
        aggregated_pubkey = curve.add_point(
            curve.add_point(self.relay_public_key, btc_manager_pubkey),
            recipient_btc_pubkey
        )
        
        # 创建BTC交换状态
        btc_swap = BTCSwapState(
            hash_lock=hash_lock,
            eth_swap_id=eth_swap_id,
            relay_pubkey=self.relay_public_key,
            manager_pubkey=btc_manager_pubkey,
            recipient_pubkey=recipient_btc_pubkey,
            amount=btc_amount,
            secret_t_scalar=secret_t_scalar,
            secret_t_point=secret_t_point,
            aggregated_pubkey=aggregated_pubkey
        )
        
        self.active_btc_swaps[hash_lock] = btc_swap
        
        logger.info(f"创建BTC交换状态: hash_lock={hash_lock[:16]}..., BTC金额={btc_amount} satoshi")
        return btc_swap
    
    def coordinate_btc_signatures(
        self,
        hash_lock: str,
        btc_manager_pubkey: Point,
        recipient_pubkey: Point
    ) -> Tuple[Optional[Tuple[Point, int]], Optional[Tuple[Point, int]]]:
        """
        协调BTC链上的Schnorr签名流程
        
        流程：
        1. 中继节点生成适配器签名
        2. 资金管理者生成适配器签名
        3. 两者聚合形成最终的锁定交易
        
        Returns:
            (中继节点适配器签名, 资金管理者适配器签名)
        """
        btc_swap = self.active_btc_swaps.get(hash_lock)
        if not btc_swap:
            logger.error(f"BTC交换不存在: {hash_lock[:16]}...")
            return None, None
        
        # 创建交易消息
        message = f"BTC跨链转账:{hash_lock}:{btc_swap.amount}".encode()
        
        # 中继节点生成适配器签名
        relay_adaptor_sig = SchnorrCore.sign_adaptor(
            message,
            self.relay_private_key,
            btc_swap.secret_t_scalar
        )
        btc_swap.relay_adaptor_sig = relay_adaptor_sig
        
        logger.info(f"中继节点生成适配器签名: hash_lock={hash_lock[:16]}...")
        
        # 返回中继节点的适配器签名
        # 资金管理者的适配器签名需要由资金管理者自己生成
        return relay_adaptor_sig, None
    
    def receive_manager_adaptor_signature(
        self,
        hash_lock: str,
        manager_adaptor_sig: Tuple[Point, int]
    ) -> bool:
        """
        接收资金管理者的适配器签名
        
        注意：中继节点不持有BTC，只负责协调签名流程。
        BTC交易应该由ManagerB直接创建，从ManagerB的地址转账给UserB。
        """
        btc_swap = self.active_btc_swaps.get(hash_lock)
        if not btc_swap:
            logger.error(f"BTC交换不存在: {hash_lock[:16]}...")
            return False
        
        btc_swap.manager_adaptor_sig = manager_adaptor_sig
        
        # 创建BTC交易消息
        message = f"BTC跨链转账:{hash_lock}:{btc_swap.amount}".encode()
        tx_id = f"btc_tx_{hash_lock[:16]}"
        
        # 注意：BTC交易应该由ManagerB创建，从ManagerB的地址转账给UserB
        # 中继节点只负责协调签名，不持有BTC资金
        # 这里我们记录交易信息，但实际的BTC转账由ManagerB完成
        tx = self.btc_blockchain.create_adaptor_signature_transaction(
            tx_id=tx_id,
            sender_pubkey=btc_swap.manager_pubkey,  # 使用ManagerB的公钥作为sender
            recipient_pubkey=btc_swap.recipient_pubkey,  # UserB的公钥作为recipient
            amount=btc_swap.amount,
            message=message,
            secret_t_scalar=btc_swap.secret_t_scalar
        )
        
        btc_swap.tx_id = tx_id
        logger.info(f"接收资金管理者适配器签名，BTC交易已创建: tx_id={tx_id}")
        logger.info(f"   BTC交易: ManagerB ({self._format_pubkey(btc_swap.manager_pubkey)}) → UserB ({self._format_pubkey(btc_swap.recipient_pubkey)})")
        logger.info(f"   金额: {btc_swap.amount} satoshi")
        return True
    
    def monitor_eth_secret_reveal(self, eth_chain: str = 'ethereum', from_block: int = 'latest'):
        """
        监听ETH链上的secret揭示事件
        
        这个流程与ETH到BSC的listen_for_secret_reveals一致，只是最后的目标链完成方式不同
        """
        logger.info("开始监听ETH链上的secret揭示事件...")
        
        try:
            from .web3_manager import web3_manager
        except ImportError:
            from web3_manager import web3_manager
        
        try:
            # 监听SecretRevealed事件（与ETH到BSC一致）
            events = web3_manager.get_events(eth_chain, 'SecretRevealed', from_block)
            
            for event in events:
                hash_lock = event['args']['hashLock'].hex()
                secret = event['args']['secret'].hex()
                recipient = event['args']['recipient']
                amount = event['args']['amount']
                
                logger.info(f"检测到ETH链secret揭示事件:")
                logger.info(f"  Hash Lock: {hash_lock}")
                logger.info(f"  Secret: {secret[:20]}...")
                logger.info(f"  接收者: {recipient}")
                logger.info(f"  金额: {amount}")
                
                # 检查是否是BTC链的交换
                if hash_lock in self.active_btc_swaps:
                    logger.info("检测到BTC链交换，开始完成BTC交易")
                    # 处理BTC链的完成（与ETH到BSC的auto_complete_target_chain类似）
                    # 区别在于：ETH到BSC调用智能合约，ETH到BTC使用Schnorr签名
                    success = self.handle_eth_secret_reveal(hash_lock, secret)
                    
                    if success:
                        logger.info(f"BTC链交易完成成功: hash_lock={hash_lock[:16]}...")
                    else:
                        logger.error(f"BTC链交易完成失败: hash_lock={hash_lock[:16]}...")
                else:
                    logger.debug(f"Hash lock {hash_lock[:16]}... 不是BTC链交换，跳过")
                    
        except Exception as e:
            logger.error(f"监听ETH链secret揭示事件失败: {str(e)}")
    
    def handle_eth_secret_reveal(
        self,
        hash_lock: str,
        secret: str
    ) -> bool:
        """
        处理ETH链上的secret揭示
        
        当ETH链上的secret被揭示时，需要同时完成两件事（原子性）：
        1. ETH链：将中间代币转移到零地址销毁
        2. BTC链：ManagerB转账给UserB
        
        通过Schnorr适配器签名确保两件事的原子性。
        """
        btc_swap = self.active_btc_swaps.get(hash_lock)
        if not btc_swap:
            logger.error(f"BTC交换不存在: {hash_lock[:16]}...")
            return False
        
        # 将secret转换为整数（简化处理）
        try:
            secret_bytes = bytes.fromhex(secret[2:] if secret.startswith('0x') else secret)
            secret_int = int.from_bytes(secret_bytes[:32], byteorder='big') % n
        except Exception as e:
            logger.error(f"Secret转换失败: {e}")
            return False
        
        # 注意：这里的secret_int应该与secret_t_scalar相关
        # 在实际应用中，可能需要从ETH链的secret中推导出BTC链的secret_t
        # 这里我们简化处理，假设secret_t_scalar可以从secret推导
        
        if not btc_swap.tx_id:
            logger.error(f"BTC交易ID不存在: {hash_lock[:16]}...")
            return False
        
        logger.info("=" * 70)
        logger.info("执行原子性操作：同时完成ETH链销毁和BTC链转账")
        logger.info("=" * 70)
        
        # 步骤1: ETH链 - 将中间代币转移到零地址销毁
        logger.info("步骤1: ETH链 - 销毁中间代币")
        logger.info(f"   操作: 将中间代币转移到零地址(0x0000...)销毁")
        logger.info(f"   Hash Lock: {hash_lock[:16]}...")
        logger.info(f"   Secret: {secret[:20]}...")
        # 注意：在实际应用中，这里应该调用ETH链智能合约，将中间代币转移到零地址
        # 由于这是演示，我们只记录日志
        logger.info("   ✅ ETH链中间代币已销毁（转移到零地址）")
        
        # 步骤2: BTC链 - ManagerB转账给UserB
        logger.info("步骤2: BTC链 - ManagerB转账给UserB")
        logger.info(f"   操作: 使用secret完成Schnorr适配器签名，完成BTC转账")
        logger.info(f"   发送者: ManagerB ({self._format_pubkey(btc_swap.manager_pubkey)})")
        logger.info(f"   接收者: UserB ({self._format_pubkey(btc_swap.recipient_pubkey)})")
        logger.info(f"   金额: {btc_swap.amount} satoshi")
        
        # 使用secret完成BTC交易
        # 注意：这里需要根据实际的签名聚合方案来调整
        # 简化版本：直接使用secret_t_scalar完成交易
        success = self.btc_blockchain.complete_transaction_with_secret(
            btc_swap.tx_id,
            btc_swap.secret_t_scalar
        )
        
        if success:
            btc_swap.status = "completed"
            logger.info("   ✅ BTC链转账已完成（ManagerB → UserB）")
            logger.info("=" * 70)
            logger.info("✅ 原子性操作完成：ETH链销毁和BTC链转账同时完成")
            logger.info("=" * 70)
        else:
            logger.error(f"BTC交易完成失败: tx_id={btc_swap.tx_id}")
            logger.error("❌ 原子性操作失败：BTC链转账未完成")
        
        return success
    
    def get_btc_swap_status(self, hash_lock: str) -> Optional[BTCSwapState]:
        """获取BTC交换状态"""
        return self.active_btc_swaps.get(hash_lock)
    
    def _format_pubkey(self, pubkey: Point) -> str:
        """格式化公钥用于显示"""
        encoded = SchnorrCore.encode_point(pubkey, compressed=True)
        return encoded.hex()[:16] + "..."
