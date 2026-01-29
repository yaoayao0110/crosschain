"""
wallet_agent.py
----------------
客户端钱包代理：封装参与者（如 Alice/Bob/Carol）的行为逻辑。

依赖：
- SchnorrCore: 椭圆曲线 Schnorr 与 Adaptor 签名核心（来自 crypto_core.py）
- MockBlockchain: 区块链模拟器（来自 blockchain_sim.py）

注意：本模块用于教学/演示，不包含真实钱包的安全措施。
"""

from __future__ import annotations

from typing import Optional, Tuple

from crypto_core import SchnorrCore
from blockchain_sim import MockBlockchain

try:
    # 仅用于类型标注和展示（不强依赖）
    from ecpy.curves import Point
except Exception:  # pragma: no cover - 运行环境缺失时忽略类型导入
    Point = object  # type: ignore


class WalletAgent:
    """通用钱包代理，管理密钥并与链交互。"""

    def __init__(self, name: str, blockchain: MockBlockchain) -> None:
        """初始化代理：生成密钥并打印公钥坐标。"""
        self.name = name
        self.blockchain = blockchain

        # 生成私钥（随机标量）与对应公钥点 P = d*G
        self.private_key: int = SchnorrCore._rand_scalar()
        self.public_key: Point = SchnorrCore.pubkey_gen(self.private_key)

        # 初始化日志（打印公钥坐标，便于观察）
        print(
            f"[Init] {self.name} 公钥: x={hex(int(self.public_key.x))}, y={hex(int(self.public_key.y))}"
        )

    # ------------------------------------------------------------------
    # A. 生成适配器签名（只提供给对手方验证，不上链）
    # ------------------------------------------------------------------
    def create_adaptor_offer(
        self,
        message: bytes,
        verify_pubkey: Point,
        secret_t_point,
    ) -> Tuple[Point, int]:
        """创建适配器签名 (R, s')，用于离线提供给对手方验证。

        参数：
        - message: 消息（交易内容摘要，字节串）。
        - verify_pubkey: 对手方的公钥（此处仅保留接口与日志，签名不使用）。
        - secret_t_point: 约定的秘密 t 或其公钥点 T=t*G。

        说明：
        - Adaptor 签名核心公式：s' = k + e*d + t  (mod n)。
        - 因此签名时需要秘密标量 t；若仅给出 T 则无法计算 s' 的数值。
        - 本实现接受两种形式：
            * 若传入为 int（标量 t），直接调用 SchnorrCore.sign_adaptor。
            * 若传入为曲线点（T），将抛出异常提示需要标量 t。
        """
        # 记录对手方公钥仅作可视化/接口保留
        _ = verify_pubkey

        # 规范：签名阶段必须掌握 t 的标量值，否则无法计算 s'。
        if isinstance(secret_t_point, int):
            t_scalar: int = secret_t_point
        else:
            raise ValueError(
                "create_adaptor_offer 需要秘密标量 t 才能签名；当前传入的是点 T。"
            )

        # 使用 SchnorrCore 生成适配器签名：
        # R = k*G, e = H(R||P||m), s' = (k + e*d + t) mod n
        R, s_prime = SchnorrCore.sign_adaptor(message, self.private_key, t_scalar)
        print(f"[AdaptorOffer] {self.name} 生成适配器签名（仅离线提供）。")
        return R, s_prime

    # ------------------------------------------------------------------
    # B. 领取资金（持有完整秘密 t 后，补全签名并广播）
    # ------------------------------------------------------------------
    def claim_funds(
        self,
        tx_id: str,
        message: bytes,
        lock_pubkey: Point,
        secret_scalar: int,
        adaptor_signature: Tuple[Point, int],
    ) -> bool:
        """持有秘密 t 后，将适配器签名补全为标准 Schnorr 签名并广播。"""
        # 数学：s = (s' - t) mod n
        valid_signature = SchnorrCore.adapt(adaptor_signature, secret_scalar)

        # 广播交易：链上仅验证标准 Schnorr 签名 s*G == R + e*P
        ok = self.blockchain.broadcast_transaction(tx_id, lock_pubkey, message, valid_signature)
        if ok:
            print(f"{self.name} 成功领取资金！")
        return ok

    # ------------------------------------------------------------------
    # C. 监听并提取秘密（Bob 的核心逻辑）
    # ------------------------------------------------------------------
    def monitor_and_extract(
        self,
        tx_id_to_watch: str,
        my_adaptor_signature: Tuple[Point, int],
    ) -> Optional[int]:
        """监听链上交易，若发现对应见证（有效签名），则与我手中的适配器签名对比提取秘密 t。

        数学：t = (s' - s) mod n，其中 s' 来自我的适配器签名，s 来自链上有效签名。
        """
        published_sig = self.blockchain.get_witness(tx_id_to_watch)
        if published_sig is None:
            return None

        # 提取秘密：t = (s' - s) mod n
        t = SchnorrCore.extract(my_adaptor_signature, published_sig)
        print(f"{self.name} 从交易 {tx_id_to_watch} 中提取到了秘密！")
        return t
