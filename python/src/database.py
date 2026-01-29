"""
数据库模型和存储层 - 可选功能
支持将跨链交换状态持久化到数据库
如果数据库不可用，自动回退到内存存储
"""
import os
import logging
from typing import Optional, Dict, List, Any, Union
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

# 尝试导入SQLAlchemy，如果失败则禁用数据库功能
try:
    from sqlalchemy import create_engine, Column, String, Integer, BigInteger, DateTime, Enum as SQLEnum, Text, Boolean
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker, Session
    from sqlalchemy.exc import SQLAlchemyError
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    logger.warning("SQLAlchemy not available, database persistence disabled")

if SQLALCHEMY_AVAILABLE:
    Base = declarative_base()
else:
    Base = None


class SwapStatusDB(str, Enum):
    """跨链交换状态枚举（数据库版本）"""
    INITIATED = "initiated"
    COMPLETED = "completed"
    REFUNDED = "refunded"
    EXPIRED = "expired"
    FAILED = "failed"


if SQLALCHEMY_AVAILABLE:
    class CrossChainSwapDB(Base):
        """跨链交换数据库模型"""
        __tablename__ = 'cross_chain_swaps'
        
        swap_id = Column(String(66), primary_key=True)  # 0x + 64 hex chars
        source_chain = Column(String(20), nullable=False)
        target_chain = Column(String(20), nullable=False)
        sender = Column(String(42), nullable=False)
        recipient = Column(String(42), nullable=False)
        amount = Column(BigInteger, nullable=False)
        hash_lock = Column(String(66), nullable=False, index=True)
        secret = Column(Text, nullable=True)  # 加密存储
        time_lock = Column(BigInteger, nullable=False)
        status = Column(SQLEnum(SwapStatusDB), nullable=False, default=SwapStatusDB.INITIATED)
        created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
        updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
        source_tx_hash = Column(String(66), nullable=True)
        target_tx_hash = Column(String(66), nullable=True)
        
        def to_dict(self) -> Dict[str, Any]:
            """转换为字典"""
            return {
                'swap_id': self.swap_id,
                'source_chain': self.source_chain,
                'target_chain': self.target_chain,
                'sender': self.sender,
                'recipient': self.recipient,
                'amount': str(self.amount),
                'hash_lock': self.hash_lock,
                'secret': self.secret,
                'time_lock': self.time_lock,
                'status': self.status.value,
                'created_at': self.created_at.isoformat() if self.created_at else None,
                'source_tx_hash': self.source_tx_hash,
                'target_tx_hash': self.target_tx_hash
            }


class DatabaseStorage:
    """数据库存储层 - 可选功能"""
    
    def __init__(self, database_url: Optional[str] = None) -> None:
        """
        初始化数据库存储
        
        Args:
            database_url: 数据库URL，如果为None则禁用数据库功能
        """
        self.enabled: bool = False
        self.engine: Optional[Any] = None  # sqlalchemy.engine.Engine
        self.SessionLocal: Optional[Any] = None  # sqlalchemy.orm.sessionmaker
        
        if not SQLALCHEMY_AVAILABLE:
            logger.info("SQLAlchemy not available, using memory storage only")
            return
        
        if database_url is None:
            # 尝试从环境变量获取
            database_url = os.getenv('DATABASE_URL', 'sqlite:///crosschain.db')
        
        try:
            # 创建数据库引擎
            self.engine = create_engine(
                database_url,
                echo=False,  # 设置为True可以看到SQL日志
                pool_pre_ping=True,  # 连接池健康检查
                connect_args={'check_same_thread': False} if 'sqlite' in database_url else {}
            )
            
            # 创建会话工厂
            self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
            
            # 创建表（如果不存在）
            Base.metadata.create_all(bind=self.engine)
            
            self.enabled = True
            logger.info(f"Database storage enabled: {database_url}")
            
        except Exception as e:
            logger.warning(f"Failed to initialize database storage: {e}, using memory storage only")
            self.enabled = False
    
    def get_session(self) -> Optional[Session]:
        """获取数据库会话"""
        if not self.enabled or not self.SessionLocal:
            return None
        return self.SessionLocal()
    
    def save_swap(self, swap_data: Dict[str, Any]) -> bool:
        """
        保存跨链交换到数据库
        
        Args:
            swap_data: 交换数据字典
        
        Returns:
            是否成功
        """
        if not self.enabled:
            return False
        
        session = self.get_session()
        if not session:
            return False
        
        try:
            # 转换状态
            status = SwapStatusDB(swap_data.get('status', 'initiated'))
            
            # 创建或更新记录
            swap = session.query(CrossChainSwapDB).filter_by(swap_id=swap_data['swap_id']).first()
            
            if swap:
                # 更新现有记录
                swap.source_chain = swap_data['source_chain']
                swap.target_chain = swap_data['target_chain']
                swap.sender = swap_data['sender']
                swap.recipient = swap_data['recipient']
                swap.amount = int(swap_data['amount'])
                swap.hash_lock = swap_data['hash_lock']
                swap.secret = swap_data.get('secret')
                swap.time_lock = swap_data['time_lock']
                swap.status = status
                swap.source_tx_hash = swap_data.get('source_tx_hash')
                swap.target_tx_hash = swap_data.get('target_tx_hash')
                swap.updated_at = datetime.utcnow()
            else:
                # 创建新记录
                swap = CrossChainSwapDB(
                    swap_id=swap_data['swap_id'],
                    source_chain=swap_data['source_chain'],
                    target_chain=swap_data['target_chain'],
                    sender=swap_data['sender'],
                    recipient=swap_data['recipient'],
                    amount=int(swap_data['amount']),
                    hash_lock=swap_data['hash_lock'],
                    secret=swap_data.get('secret'),
                    time_lock=swap_data['time_lock'],
                    status=status,
                    created_at=datetime.fromtimestamp(swap_data.get('created_at', datetime.utcnow().timestamp())),
                    source_tx_hash=swap_data.get('source_tx_hash'),
                    target_tx_hash=swap_data.get('target_tx_hash')
                )
                session.add(swap)
            
            session.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save swap to database: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def get_swap(self, swap_id: str) -> Optional[Dict[str, Any]]:
        """
        从数据库获取跨链交换
        
        Args:
            swap_id: 交换ID
        
        Returns:
            交换数据字典，如果不存在则返回None
        """
        if not self.enabled:
            return None
        
        session = self.get_session()
        if not session:
            return None
        
        try:
            swap = session.query(CrossChainSwapDB).filter_by(swap_id=swap_id).first()
            if swap:
                return swap.to_dict()
            return None
        except Exception as e:
            logger.error(f"Failed to get swap from database: {e}")
            return None
        finally:
            session.close()
    
    def get_all_swaps(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取所有跨链交换
        
        Args:
            status: 可选的状态过滤
        
        Returns:
            交换数据列表
        """
        if not self.enabled:
            return []
        
        session = self.get_session()
        if not session:
            return []
        
        try:
            query = session.query(CrossChainSwapDB)
            if status:
                query = query.filter_by(status=SwapStatusDB(status))
            swaps = query.all()
            return [swap.to_dict() for swap in swaps]
        except Exception as e:
            logger.error(f"Failed to get swaps from database: {e}")
            return []
        finally:
            session.close()
    
    def update_swap_status(self, swap_id: str, status: str, **kwargs: Any) -> bool:
        """
        更新交换状态
        
        Args:
            swap_id: 交换ID
            status: 新状态
            **kwargs: 其他要更新的字段
        
        Returns:
            是否成功
        """
        if not self.enabled:
            return False
        
        session = self.get_session()
        if not session:
            return False
        
        try:
            swap = session.query(CrossChainSwapDB).filter_by(swap_id=swap_id).first()
            if swap:
                swap.status = SwapStatusDB(status)
                swap.updated_at = datetime.utcnow()
                
                # 更新其他字段
                for key, value in kwargs.items():
                    if hasattr(swap, key):
                        setattr(swap, key, value)
                
                session.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to update swap status: {e}")
            session.rollback()
            return False
        finally:
            session.close()


# 全局数据库存储实例（可选）
_db_storage: Optional[DatabaseStorage] = None


def get_db_storage() -> DatabaseStorage:
    """获取数据库存储实例（单例模式）"""
    global _db_storage
    if _db_storage is None:
        _db_storage = DatabaseStorage()
    return _db_storage
