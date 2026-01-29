"""
BTC链模拟器 - 使用Schnorr签名进行BTC转账
模拟BTC链上的资金管理和转账操作
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../../schnorr'))

from typing import Optional, Dict, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

try:
    from crypto_core import SchnorrCore
    from ecpy.curves import Point
except ImportError:
    # 如果无法导入，尝试从schnorr目录导入
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../schnorr'))
    from crypto_core import SchnorrCore
    from ecpy.curves import Point

logger = logging.getLogger(__name__)


class BTCTransactionStatus(Enum):
    """BTC交易状态"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"


@dataclass
class BTCTransaction:
    """BTC交易结构"""
    tx_id: str
    sender_pubkey: Point
    recipient_pubkey: Point
    amount: int  # BTC数量（以satoshi为单位）
    message: bytes  # 交易消息
    adaptor_signature: Optional[Tuple[Point, int]] = None  # 适配器签名
    valid_signature: Optional[Tuple[Point, int]] = None  # 有效签名
    status: BTCTransactionStatus = BTCTransactionStatus.PENDING
    secret: Optional[int] = None  # 用于提取的秘密


class BTCBlockchain:
    """BTC链模拟器 - 使用Schnorr签名验证交易"""
    
    def __init__(self):
        """初始化BTC链"""
        self.ledger: Dict[str, BTCTransaction] = {}
        self.balances: Dict[str, int] = {}  # 公钥字符串 -> 余额（satoshi）
        self.locked_funds: Dict[str, Dict[str, int]] = {}  # hash_lock -> {公钥字符串: 锁定金额}
        logger.info("BTC链模拟器已初始化")
    
    def _pubkey_to_str(self, pubkey: Point) -> str:
        """将公钥转换为字符串（用于字典键）"""
        return SchnorrCore.encode_point(pubkey, compressed=True).hex()
    
    def register_address(self, pubkey: Point, initial_balance: int = 0):
        """注册BTC地址（公钥）"""
        pubkey_str = self._pubkey_to_str(pubkey)
        if pubkey_str not in self.balances:
            self.balances[pubkey_str] = initial_balance
            logger.info(f"注册BTC地址: {self._format_pubkey(pubkey)}, 初始余额: {initial_balance} satoshi")
    
    def get_balance(self, pubkey: Point) -> int:
        """获取地址余额"""
        pubkey_str = self._pubkey_to_str(pubkey)
        return self.balances.get(pubkey_str, 0)
    
    def lock_funds(self, hash_lock: str, pubkey: Point, amount: int):
        """锁定资金用于跨链交换"""
        pubkey_str = self._pubkey_to_str(pubkey)
        if hash_lock not in self.locked_funds:
            self.locked_funds[hash_lock] = {}
        
        if pubkey_str not in self.locked_funds[hash_lock]:
            self.locked_funds[hash_lock][pubkey_str] = 0
        
        self.locked_funds[hash_lock][pubkey_str] += amount
        self.balances[pubkey_str] = self.balances.get(pubkey_str, 0) - amount
        logger.info(f"锁定资金: {self._format_pubkey(pubkey)}, 金额: {amount} satoshi, hash_lock: {hash_lock[:16]}...")
    
    def create_adaptor_signature_transaction(
        self,
        tx_id: str,
        sender_pubkey: Point,
        recipient_pubkey: Point,
        amount: int,
        message: bytes,
        secret_t_scalar: int
    ) -> BTCTransaction:
        """创建适配器签名交易"""
        # 生成适配器签名
        adaptor_sig = SchnorrCore.sign_adaptor(message, self._get_private_key_for_pubkey(sender_pubkey), secret_t_scalar)
        
        tx = BTCTransaction(
            tx_id=tx_id,
            sender_pubkey=sender_pubkey,
            recipient_pubkey=recipient_pubkey,
            amount=amount,
            message=message,
            adaptor_signature=adaptor_sig
        )
        
        self.ledger[tx_id] = tx
        logger.info(f"创建适配器签名交易: {tx_id[:16]}..., 发送者: {self._format_pubkey(sender_pubkey)}")
        return tx
    
    def verify_adaptor_signature(
        self,
        tx_id: str,
        secret_t_point: Point
    ) -> bool:
        """验证适配器签名"""
        tx = self.ledger.get(tx_id)
        if not tx or not tx.adaptor_signature:
            return False
        
        return SchnorrCore.verify_adaptor(
            tx.message,
            tx.sender_pubkey,
            tx.adaptor_signature,
            secret_t_point
        )
    
    def complete_transaction_with_secret(
        self,
        tx_id: str,
        secret_t_scalar: int
    ) -> bool:
        """使用秘密完成交易（将适配器签名转换为有效签名）"""
        tx = self.ledger.get(tx_id)
        if not tx or not tx.adaptor_signature:
            logger.error(f"交易不存在或没有适配器签名: {tx_id}")
            return False
        
        # 将适配器签名转换为有效签名
        valid_sig = SchnorrCore.adapt(tx.adaptor_signature, secret_t_scalar)
        tx.valid_signature = valid_sig
        tx.secret = secret_t_scalar
        
        # 验证有效签名
        if not SchnorrCore.verify(tx.message, tx.sender_pubkey, valid_sig):
            logger.error(f"有效签名验证失败: {tx_id}")
            return False
        
        # 执行转账
        sender_pubkey_str = self._pubkey_to_str(tx.sender_pubkey)
        sender_balance = self.balances.get(sender_pubkey_str, 0)
        if sender_balance < tx.amount:
            logger.error(f"余额不足: {self._format_pubkey(tx.sender_pubkey)}, 余额: {sender_balance}, 需要: {tx.amount}")
            return False
        
        # 更新余额
        sender_pubkey_str = self._pubkey_to_str(tx.sender_pubkey)
        recipient_pubkey_str = self._pubkey_to_str(tx.recipient_pubkey)
        self.balances[sender_pubkey_str] = sender_balance - tx.amount
        self.balances[recipient_pubkey_str] = self.balances.get(recipient_pubkey_str, 0) + tx.amount
        
        tx.status = BTCTransactionStatus.CONFIRMED
        logger.info(f"交易完成: {tx_id[:16]}..., 金额: {tx.amount} satoshi")
        return True
    
    def extract_secret_from_transaction(
        self,
        tx_id: str,
        my_adaptor_signature: Tuple[Point, int]
    ) -> Optional[int]:
        """从已完成的交易中提取秘密"""
        tx = self.ledger.get(tx_id)
        if not tx or not tx.valid_signature:
            return None
        
        try:
            secret = SchnorrCore.extract(my_adaptor_signature, tx.valid_signature)
            logger.info(f"从交易 {tx_id[:16]}... 中提取秘密成功")
            return secret
        except Exception as e:
            logger.error(f"提取秘密失败: {e}")
            return None
    
    def get_transaction(self, tx_id: str) -> Optional[BTCTransaction]:
        """获取交易信息"""
        return self.ledger.get(tx_id)
    
    def _get_private_key_for_pubkey(self, pubkey: Point) -> int:
        """获取公钥对应的私钥（模拟，实际应用中应该从密钥库获取）"""
        # 这是一个简化的实现，实际应用中应该使用安全的密钥管理系统
        # 这里我们使用一个映射来存储私钥
        if not hasattr(self, '_pubkey_to_privkey'):
            self._pubkey_to_privkey = {}
        
        pubkey_str = self._pubkey_to_str(pubkey)
        if pubkey_str not in self._pubkey_to_privkey:
            # 生成新的私钥（仅用于演示）
            privkey = SchnorrCore._rand_scalar()
            self._pubkey_to_privkey[pubkey_str] = privkey
        
        return self._pubkey_to_privkey[pubkey_str]
    
    def register_private_key(self, pubkey: Point, privkey: int):
        """注册公钥和私钥的映射"""
        if not hasattr(self, '_pubkey_to_privkey'):
            self._pubkey_to_privkey = {}
        pubkey_str = self._pubkey_to_str(pubkey)
        self._pubkey_to_privkey[pubkey_str] = privkey
    
    def _format_pubkey(self, pubkey: Point) -> str:
        """格式化公钥用于显示"""
        encoded = SchnorrCore.encode_point(pubkey, compressed=True)
        return encoded.hex()[:16] + "..."
