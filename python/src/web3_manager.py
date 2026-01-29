"""
Web3 connection and contract interaction manager
"""
import logging
from typing import Dict, Optional, Any, Tuple
from web3 import Web3
from web3.contract import Contract
from web3.exceptions import TransactionNotFound, BlockNotFound
from eth_account import Account
from hexbytes import HexBytes
import time

try:
    from .config import config, ChainConfig
    from .error_handler import retry, ErrorContext, handle_error, is_retryable_error
except ImportError:
    from config import config, ChainConfig
    try:
        from error_handler import retry, ErrorContext, handle_error, is_retryable_error
    except ImportError:
        # 如果error_handler不可用，使用简单的占位符
        def retry(*args, **kwargs):
            def decorator(func):
                return func
            return decorator
        ErrorContext = None
        def handle_error(e, context=None):
            return str(e)
        def is_retryable_error(e):
            return False

logger = logging.getLogger(__name__)

# 彻底禁用 Web3 的详细 RPC 日志输出
# 禁用所有 Web3 相关的日志记录器
for logger_name in ['web3', 'web3.providers', 'web3.providers.rpc', 'web3.middleware', 
                    'urllib3', 'urllib3.connectionpool', 'httpcore', 'httpx', 
                    'requests', 'requests.packages.urllib3']:
    logging.getLogger(logger_name).setLevel(logging.CRITICAL)
    logging.getLogger(logger_name).disabled = True

# 禁用根日志记录器的 DEBUG 和 INFO 级别输出（仅针对 Web3 相关）
logging.getLogger().setLevel(logging.WARNING)

class Web3Manager:
    """Manages Web3 connections and contract interactions for multiple chains"""
    
    def __init__(self):
        self.connections: Dict[str, Web3] = {}
        self.contracts: Dict[str, Contract] = {}
        self.accounts: Dict[str, Any] = {}
        self._initialize_connections()
    
    def _initialize_connections(self):
        """Initialize Web3 connections for all configured chains"""
        for chain_name, chain_config in config.CHAINS.items():
            try:
                # Create Web3 connection
                w3 = Web3(Web3.HTTPProvider(chain_config.rpc_url))
                
                # Test connection
                if not w3.is_connected():
                    logger.error(f"Failed to connect to {chain_name} at {chain_config.rpc_url}")
                    continue
                
                self.connections[chain_name] = w3
                
                # Initialize contract if address is provided
                if chain_config.contract_address:
                    contract = w3.eth.contract(
                        address=chain_config.contract_address,
                        abi=config.CONTRACT_ABI
                    )
                    self.contracts[chain_name] = contract
                
                # Initialize manager account
                if config.CROSS_CHAIN.manager_private_key:
                    account = Account.from_key(config.CROSS_CHAIN.manager_private_key)
                    self.accounts[chain_name] = account
                
                logger.info(f"Initialized {chain_name} connection successfully")
                
            except Exception as e:
                logger.error(f"Failed to initialize {chain_name}: {str(e)}")
    
    def get_web3(self, chain: str) -> Optional[Web3]:
        """Get Web3 instance for a chain"""
        return self.connections.get(chain)
    
    def get_contract(self, chain: str) -> Optional[Contract]:
        """Get contract instance for a chain"""
        return self.contracts.get(chain)
    
    def get_account(self, chain: str) -> Optional[Any]:
        """Get account for a chain"""
        return self.accounts.get(chain)
    
    def get_latest_block(self, chain: str) -> Optional[int]:
        """Get latest block number for a chain"""
        w3 = self.get_web3(chain)
        if not w3:
            return None
        
        try:
            # 彻底禁用详细日志
            import logging
            loggers_to_disable = ['web3', 'urllib3', 'httpcore', 'httpx']
            original_levels = {}
            for logger_name in loggers_to_disable:
                lg = logging.getLogger(logger_name)
                original_levels[logger_name] = lg.level
                lg.setLevel(logging.CRITICAL)
                lg.disabled = True
            
            try:
                block_number = w3.eth.block_number
                return block_number
            finally:
                # 恢复原始日志级别
                for logger_name, original_level in original_levels.items():
                    lg = logging.getLogger(logger_name)
                    lg.disabled = False
                    lg.setLevel(original_level)
        except Exception as e:
            logger.error(f"Failed to get latest block for {chain}: {str(e)}")
            return None
    
    def get_transaction_receipt(self, chain: str, tx_hash: str) -> Optional[Dict]:
        """Get transaction receipt"""
        w3 = self.get_web3(chain)
        if not w3:
            return None
        
        try:
            # 彻底禁用详细日志
            import logging
            loggers_to_disable = ['web3', 'urllib3', 'httpcore', 'httpx']
            original_levels = {}
            for logger_name in loggers_to_disable:
                lg = logging.getLogger(logger_name)
                original_levels[logger_name] = lg.level
                lg.setLevel(logging.CRITICAL)
                lg.disabled = True
            
            try:
                receipt = w3.eth.get_transaction_receipt(tx_hash)
                return receipt
            finally:
                # 恢复原始日志级别
                for logger_name, original_level in original_levels.items():
                    lg = logging.getLogger(logger_name)
                    lg.disabled = False
                    lg.setLevel(original_level)
        except TransactionNotFound:
            return None
        except Exception as e:
            logger.error(f"Failed to get transaction receipt for {tx_hash} on {chain}: {str(e)}")
            return None
    
    @retry(max_attempts=2, delay=2.0, backoff=1.5)
    def wait_for_transaction(self, chain: str, tx_hash: str, timeout: int = 300) -> Optional[Dict]:
        """Wait for transaction to be mined with retry mechanism"""
        w3 = self.get_web3(chain)
        if not w3:
            return None
        
        context = {'chain': chain, 'tx_hash': tx_hash, 'operation': 'wait_for_transaction'}
        
        if ErrorContext:
            with ErrorContext("等待交易确认", **context):
                return self._wait_for_transaction_internal(w3, tx_hash, timeout, chain)
        else:
            return self._wait_for_transaction_internal(w3, tx_hash, timeout, chain)
    
    def _wait_for_transaction_internal(self, w3, tx_hash: str, timeout: int, chain: str) -> Optional[Dict]:
        """Internal method to wait for transaction"""
        try:
            # 彻底禁用所有相关日志，避免输出大量 RPC 调用日志
            import logging
            loggers_to_disable = ['web3', 'urllib3', 'httpcore', 'httpx', 'requests']
            original_levels = {}
            for logger_name in loggers_to_disable:
                lg = logging.getLogger(logger_name)
                original_levels[logger_name] = lg.level
                lg.setLevel(logging.CRITICAL)
                lg.disabled = True
            
            try:
                # 使用更长的轮询间隔以减少日志输出
                receipt = w3.eth.wait_for_transaction_receipt(
                    tx_hash, 
                    timeout=timeout, 
                    poll_latency=5  # 增加到5秒，减少轮询频率
                )
                return receipt
            finally:
                # 恢复原始日志级别
                for logger_name, original_level in original_levels.items():
                    lg = logging.getLogger(logger_name)
                    lg.disabled = False
                    lg.setLevel(original_level)
        except Exception as e:
            error_msg = handle_error(e, {'chain': chain, 'tx_hash': tx_hash, 'operation': 'wait_for_transaction'})
            logger.error(f"Failed to wait for transaction: {error_msg}")
            if not is_retryable_error(e):
                raise  # 不可重试的错误直接抛出
            return None
    
    @retry(max_attempts=3, delay=1.0, backoff=2.0)
    def send_transaction(self, chain: str, transaction: Dict) -> Optional[str]:
        """Send a transaction with retry mechanism"""
        w3 = self.get_web3(chain)
        account = self.get_account(chain)
        
        if not w3 or not account:
            error_msg = handle_error(
                ValueError(f"Missing Web3 connection or account for {chain}"),
                {'chain': chain, 'operation': 'send_transaction'}
            )
            logger.error(error_msg)
            return None
        
        context = {'chain': chain, 'operation': 'send_transaction', 'from': account.address}
        
        if ErrorContext:
            with ErrorContext("发送交易", **context):
                return self._send_transaction_internal(w3, account, transaction, chain)
        else:
            return self._send_transaction_internal(w3, account, transaction, chain)
    
    def _send_transaction_internal(self, w3, account, transaction: Dict, chain: str) -> Optional[str]:
        """Internal method to send transaction"""
        try:
            # Get nonce
            nonce = w3.eth.get_transaction_count(account.address)
            
            # Prepare transaction
            transaction.update({
                'nonce': nonce,
                'from': account.address,
                'chainId': config.CHAINS[chain].chain_id
            })
            
            # Estimate gas if not provided
            if 'gas' not in transaction:
                try:
                    gas_estimate = w3.eth.estimate_gas(transaction)
                    transaction['gas'] = int(gas_estimate * 1.2)  # Add 20% buffer
                except Exception as e:
                    error_msg = handle_error(e, {'chain': chain, 'operation': 'gas_estimation'})
                    logger.warning(f"Gas estimation failed: {error_msg}, using default")
                    transaction['gas'] = 200000
            
            # Set gas price if not provided
            if 'gasPrice' not in transaction:
                transaction['gasPrice'] = w3.eth.gas_price
            
            # Sign and send transaction
            signed_txn = w3.eth.account.sign_transaction(transaction, account.key)
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            logger.info(f"Transaction sent on {chain}: {tx_hash.hex()}")
            return tx_hash.hex()
            
        except Exception as e:
            error_msg = handle_error(e, {'chain': chain, 'operation': 'send_transaction'})
            logger.error(f"Failed to send transaction: {error_msg}")
            if not is_retryable_error(e):
                raise  # 不可重试的错误直接抛出
            return None
    
    def call_contract_function(self, chain: str, function_name: str, *args, **kwargs) -> Any:
        """Call a contract function (read-only)"""
        contract = self.get_contract(chain)
        if not contract:
            logger.error(f"No contract found for {chain}")
            return None
        
        try:
            function = getattr(contract.functions, function_name)
            return function(*args, **kwargs).call()
        except Exception as e:
            logger.error(f"Failed to call {function_name} on {chain}: {str(e)}")
            return None
    
    def build_transaction(self, chain: str, function_name: str, *args, **kwargs) -> Optional[Dict]:
        """Build a contract transaction"""
        contract = self.get_contract(chain)
        if not contract:
            logger.error(f"No contract found for {chain}")
            return None
        
        try:
            function = getattr(contract.functions, function_name)
            return function(*args, **kwargs).build_transaction({
                'chainId': config.CHAINS[chain].chain_id,
                'gasPrice': self.get_web3(chain).eth.gas_price
            })
        except Exception as e:
            logger.error(f"Failed to build transaction for {function_name} on {chain}: {str(e)}")
            return None
    
    def get_events(self, chain: str, event_name: str, from_block: int, to_block: int = 'latest') -> list:
        """Get contract events"""
        contract = self.get_contract(chain)
        if not contract:
            return []
        
        try:
            event_filter = getattr(contract.events, event_name).create_filter(
                fromBlock=from_block,
                toBlock=to_block
            )
            return event_filter.get_all_entries()
        except Exception as e:
            logger.error(f"Failed to get {event_name} events on {chain}: {str(e)}")
            return []
    
    def is_transaction_confirmed(self, chain: str, tx_hash: str) -> bool:
        """Check if transaction is confirmed"""
        receipt = self.get_transaction_receipt(chain, tx_hash)
        if not receipt:
            return False
        
        current_block = self.get_latest_block(chain)
        if not current_block:
            return False
        
        confirmations = current_block - receipt['blockNumber']
        required_confirmations = config.CHAINS[chain].confirmation_blocks
        
        return confirmations >= required_confirmations
    
    def get_native_balance(self, chain: str, address: str) -> Optional[int]:
        """Get native token balance (ETH/BNB)"""
        w3 = self.get_web3(chain)
        if not w3:
            return None
        
        try:
            return w3.eth.get_balance(address)
        except Exception as e:
            logger.error(f"Failed to get balance for {address} on {chain}: {str(e)}")
            return None
    
    def get_token_balance(self, chain: str, address: str) -> Optional[int]:
        """Get token balance from contract"""
        try:
            return self.call_contract_function(chain, 'balanceOf', address)
        except Exception as e:
            logger.error(f"Failed to get token balance for {address} on {chain}: {str(e)}")
            return None

# Global Web3 manager instance
web3_manager = Web3Manager()
