"""
BTC资金管理者 - 管理BTC链上的资金，参与Schnorr签名流程
"""
import sys
import os
import logging
from typing import Optional, Tuple

sys.path.append(os.path.join(os.path.dirname(__file__), '../../schnorr'))

try:
    from crypto_core import SchnorrCore
    from ecpy.curves import Point, Curve
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../schnorr'))
    from crypto_core import SchnorrCore
    from ecpy.curves import Point, Curve

try:
    from .btc_simulator import BTCBlockchain
except ImportError:
    from btc_simulator import BTCBlockchain

logger = logging.getLogger(__name__)

# 使用secp256k1曲线
curve = Curve.get_curve("secp256k1")
G = curve.generator
n = curve.order


class BTCFundManager:
    """BTC资金管理者 - 负责管理BTC链上的资金池"""
    
    def __init__(self, btc_blockchain: BTCBlockchain, initial_balance: int = 500000000):
        """
        初始化BTC资金管理者
        
        Args:
            btc_blockchain: BTC链模拟器
            initial_balance: 初始余额（satoshi），默认5 BTC
        """
        self.btc_blockchain = btc_blockchain
        
        # 生成管理者的密钥对
        self.manager_private_key = SchnorrCore._rand_scalar()
        self.manager_public_key = SchnorrCore.pubkey_gen(self.manager_private_key)
        
        # 注册管理者地址
        self.btc_blockchain.register_address(self.manager_public_key, initial_balance=initial_balance)
        
        # 注册私钥映射
        self.btc_blockchain.register_private_key(self.manager_public_key, self.manager_private_key)
        
        logger.info(f"BTC资金管理者已初始化，公钥: {self._format_pubkey(self.manager_public_key)}")
        logger.info(f"初始余额: {initial_balance / 1e8:.8f} BTC")
    
    def get_balance(self) -> int:
        """获取管理者余额"""
        return self.btc_blockchain.get_balance(self.manager_public_key)
    
    def lock_funds_for_cross_chain(
        self,
        hash_lock: str,
        amount: int
    ) -> bool:
        """
        锁定资金用于跨链交换
        
        Args:
            hash_lock: 哈希锁
            amount: 锁定金额（satoshi）
        
        Returns:
            是否成功
        """
        current_balance = self.get_balance()
        if current_balance < amount:
            logger.error(f"余额不足: 当前余额={current_balance}, 需要={amount}")
            return False
        
        self.btc_blockchain.lock_funds(hash_lock, self.manager_public_key, amount)
        logger.info(f"锁定资金: {amount / 1e8:.8f} BTC, hash_lock={hash_lock[:16]}...")
        return True
    
    def create_adaptor_signature(
        self,
        message: bytes,
        secret_t_scalar: int
    ) -> Tuple[Point, int]:
        """
        创建适配器签名
        
        Args:
            message: 交易消息
            secret_t_scalar: 秘密标量t
        
        Returns:
            适配器签名 (R, s')
        """
        adaptor_sig = SchnorrCore.sign_adaptor(
            message,
            self.manager_private_key,
            secret_t_scalar
        )
        
        logger.info(f"资金管理者创建适配器签名")
        return adaptor_sig
    
    def verify_relay_adaptor_signature(
        self,
        message: bytes,
        relay_pubkey: Point,
        relay_adaptor_sig: Tuple[Point, int],
        secret_t_point: Point
    ) -> bool:
        """
        验证中继节点的适配器签名
        
        Args:
            message: 交易消息
            relay_pubkey: 中继节点公钥
            relay_adaptor_sig: 中继节点适配器签名
            secret_t_point: 秘密点 T = t*G
        
        Returns:
            是否有效
        """
        is_valid = SchnorrCore.verify_adaptor(
            message,
            relay_pubkey,
            relay_adaptor_sig,
            secret_t_point
        )
        
        if is_valid:
            logger.info("中继节点适配器签名验证成功")
        else:
            logger.warning("中继节点适配器签名验证失败")
        
        return is_valid
    
    def _format_pubkey(self, pubkey: Point) -> str:
        """格式化公钥用于显示"""
        encoded = SchnorrCore.encode_point(pubkey, compressed=True)
        return encoded.hex()[:16] + "..."


class BTCRecipient:
    """BTC接收用户 - 接收跨链转移的BTC"""
    
    def __init__(self, btc_blockchain: BTCBlockchain, name: str = "Bob"):
        """
        初始化BTC接收用户
        
        Args:
            btc_blockchain: BTC链模拟器
            name: 用户名称
        """
        self.btc_blockchain = btc_blockchain
        self.name = name
        
        # 生成接收者的密钥对
        self.recipient_private_key = SchnorrCore._rand_scalar()
        self.recipient_public_key = SchnorrCore.pubkey_gen(self.recipient_private_key)
        
        # 注册接收者地址
        self.btc_blockchain.register_address(self.recipient_public_key, initial_balance=0)
        
        # 注册私钥映射
        self.btc_blockchain.register_private_key(self.recipient_public_key, self.recipient_private_key)
        
        logger.info(f"{self.name} (BTC接收者) 已初始化，公钥: {self._format_pubkey(self.recipient_public_key)}")
    
    def get_balance(self) -> int:
        """获取接收者余额"""
        return self.btc_blockchain.get_balance(self.recipient_public_key)
    
    def monitor_transaction(self, tx_id: str) -> Optional[int]:
        """
        监听交易，提取秘密
        
        Args:
            tx_id: 交易ID
        
        Returns:
            提取的秘密，如果交易未完成则返回None
        """
        tx = self.btc_blockchain.get_transaction(tx_id)
        if not tx or not tx.valid_signature:
            return None
        
        # 如果有适配器签名，可以提取秘密
        # 这里简化处理，实际应用中需要根据具体的签名聚合方案来提取
        logger.info(f"{self.name} 检测到交易完成: {tx_id[:16]}...")
        return tx.secret
    
    def _format_pubkey(self, pubkey: Point) -> str:
        """格式化公钥用于显示"""
        encoded = SchnorrCore.encode_point(pubkey, compressed=True)
        return encoded.hex()[:16] + "..."
