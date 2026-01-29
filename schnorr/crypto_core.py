"""
crypto_core.py
-----------------
Schnorr 签名与 Adaptor 签名（适配器签名）的底层数学核心。

实现要点：
- 使用 ECPy 的 secp256k1 椭圆曲线算术（点加、标量乘）。
- 所有涉及标量/私钥的运算都对曲线阶 n 取模。
- Challenge 哈希使用简化的“tagged hash”（此处用单次 SHA-256 近似）。

注意：该实现用于教学与演示目的，并未实现 BIP340 的所有细节
（例如 R 点 y 坐标的奇偶性规范化、确定性 nonce 派生、真实的 TaggedHash 等）。
不要在生产环境中直接使用。
"""

from __future__ import annotations

import hashlib
import secrets
from typing import Tuple

try:
    # ECPy 提供椭圆曲线及点的算术运算
    from ecpy.curves import Curve, Point
except Exception as e:  # pragma: no cover - 供用户环境提示
    raise ImportError(
        "需要安装 ECPy 库。请先运行: pip install ecpy\n"
        f"ImportError 原因: {e}"
    )


class SchnorrCore:
    """封装 Schnorr 与 Adaptor 签名的核心数学操作。"""

    # 选用 secp256k1 曲线参数
    curve = Curve.get_curve("secp256k1")
    G: Point = curve.generator
    n: int = curve.order

    # -------------------------
    # Section A: 基础工具
    # -------------------------
    @staticmethod
    def _mod_n(x: int) -> int:
        """对曲线阶 n 取模，确保标量位于 [0, n-1]。"""
        return x % SchnorrCore.n

    @staticmethod
    def encode_point(P: Point, compressed: bool = True) -> bytes:
        """将曲线点编码为字节串。

        - 若 compressed=True，使用压缩格式（33 字节）：前缀 0x02/0x03 + 32 字节 x。
        - 若 compressed=False，使用未压缩格式（65 字节）：0x04 + 32 字节 x + 32 字节 y。
        """
        x = int(P.x)
        y = int(P.y)
        x_bytes = x.to_bytes(32, byteorder="big")
        if compressed:
            prefix = 0x02 if (y % 2 == 0) else 0x03
            return bytes([prefix]) + x_bytes
        y_bytes = y.to_bytes(32, byteorder="big")
        return bytes([0x04]) + x_bytes + y_bytes

    @staticmethod
    def tagged_hash(data: bytes) -> int:
        """模拟比特币的 Tagged Hash，返回大整数（对 n 取模）。

        为简化，这里使用单次 SHA-256：e = int(sha256(data), 16) % n。
        在真实 BIP340 中，TaggedHash(tag, m) = sha256(sha256(tag)||sha256(tag)||m)。
        该实现仅用于演示挑战哈希的作用。
        """
        h = hashlib.sha256(data).digest()
        e = int.from_bytes(h, byteorder="big")
        return SchnorrCore._mod_n(e)

    @staticmethod
    def pubkey_gen(priv_key: int) -> Point:
        """公钥生成：P = d * G。

        参数：
        - priv_key: 私钥 d，应满足 1 <= d < n。

        返回：
        - 椭圆曲线点 P。
        """
        d = SchnorrCore._mod_n(priv_key)
        if d == 0:
            raise ValueError("Invalid private key: d ≡ 0 (mod n)")
        return SchnorrCore.curve.mul_point(d, SchnorrCore.G)

    @staticmethod
    def _rand_scalar() -> int:
        """生成随机标量 k ∈ [1, n-1]。"""
        # secrets.randbelow(n-1) 产生 [0, n-2]，因此 +1 落在 [1, n-1]
        return secrets.randbelow(SchnorrCore.n - 1) + 1

    @staticmethod
    def _challenge(R: Point, P: Point, message: bytes) -> int:
        """计算挑战值 e = H(R || P || message)。

        约定：R、P 均使用压缩点编码。
        """
        r_bytes = SchnorrCore.encode_point(R, compressed=True)
        p_bytes = SchnorrCore.encode_point(P, compressed=True)
        return SchnorrCore.tagged_hash(r_bytes + p_bytes + message)

    # -------------------------
    # Section B: 基础 Schnorr 签名
    # -------------------------
    @staticmethod
    def sign(message: bytes, priv_key: int) -> Tuple[Point, int]:
        """标准 Schnorr 签名。

        步骤：
        1) 生成随机 nonce k。
        2) 计算承诺点 R = k * G。
        3) 计算挑战 e = H(R || P || m)。
        4) 计算 s = (k + e * d) mod n。
        返回 (R, s)。
        """
        d = SchnorrCore._mod_n(priv_key)
        if d == 0:
            raise ValueError("Invalid private key: d ≡ 0 (mod n)")

        # 1) 随机 nonce k
        k = SchnorrCore._rand_scalar()

        # 2) R = k * G
        R = SchnorrCore.curve.mul_point(k, SchnorrCore.G)

        # 计算公钥 P = d*G
        P = SchnorrCore.curve.mul_point(d, SchnorrCore.G)

        # 3) e = H(R || P || m)
        e = SchnorrCore._challenge(R, P, message)

        # 4) s = (k + e*d) mod n
        s = SchnorrCore._mod_n(k + e * d)

        return R, s

    @staticmethod
    def verify(message: bytes, pub_key: Point, signature: Tuple[Point, int]) -> bool:
        """验证标准 Schnorr 签名。

        检查：s*G == R + e*P 是否成立。
        """
        R, s = signature
        P = pub_key

        # e = H(R || P || m)
        e = SchnorrCore._challenge(R, P, message)

        # 左侧：s * G
        left = SchnorrCore.curve.mul_point(SchnorrCore._mod_n(s), SchnorrCore.G)

        # 右侧：R + e * P
        eP = SchnorrCore.curve.mul_point(e, P)
        right = SchnorrCore.curve.add_point(R, eP)

        return left == right

    # -------------------------
    # Section C: Adaptor 签名
    # -------------------------
    @staticmethod
    def sign_adaptor(message: bytes, priv_key: int, secret_t_scalar: int) -> Tuple[Point, int]:
        """生成适配器签名（预签名）。

        公式：
            s' = (k + e*d + t) mod n

        返回：
            (R, s')
        """
        d = SchnorrCore._mod_n(priv_key)
        if d == 0:
            raise ValueError("Invalid private key: d ≡ 0 (mod n)")

        t = SchnorrCore._mod_n(secret_t_scalar)

        # 生成随机 nonce k 与 R
        k = SchnorrCore._rand_scalar()
        R = SchnorrCore.curve.mul_point(k, SchnorrCore.G)

        # 公钥 P
        P = SchnorrCore.curve.mul_point(d, SchnorrCore.G)

        # 挑战 e
        e = SchnorrCore._challenge(R, P, message)

        # s' = (k + e*d + t) mod n
        s_prime = SchnorrCore._mod_n(k + e * d + t)

        return R, s_prime

    @staticmethod
    def verify_adaptor(
        message: bytes,
        pub_key: Point,
        signature_adaptor: Tuple[Point, int],
        secret_T_point: Point,
    ) -> bool:
        """验证适配器签名有效性。

        检查：
            s' * G == R + e * P + T
        其中：
            - s' 为适配器签名中的标量
            - R 为承诺点
            - e = H(R || P || m)
            - T = t * G（t 的公钥点）
        """
        R, s_prime = signature_adaptor
        P = pub_key
        T = secret_T_point

        # 挑战 e
        e = SchnorrCore._challenge(R, P, message)

        # 左：s' * G
        left = SchnorrCore.curve.mul_point(SchnorrCore._mod_n(s_prime), SchnorrCore.G)

        # 右：R + e*P + T
        eP = SchnorrCore.curve.mul_point(e, P)
        Rp_eP = SchnorrCore.curve.add_point(R, eP)
        right = SchnorrCore.curve.add_point(Rp_eP, T)

        return left == right

    @staticmethod
    def adapt(signature_adaptor: Tuple[Point, int], secret_t_scalar: int) -> Tuple[Point, int]:
        """将适配器签名 (R, s') 变为标准签名 (R, s)。

        公式：
            s = (s' - t) mod n
        """
        R, s_prime = signature_adaptor
        t = SchnorrCore._mod_n(secret_t_scalar)
        s = SchnorrCore._mod_n(s_prime - t)
        return R, s

    @staticmethod
    def extract(signature_adaptor: Tuple[Point, int], valid_signature: Tuple[Point, int]) -> int:
        """由适配器签名与有效签名提取秘密 t。

        公式：
            t = (s' - s) mod n
        """
        R1, s_prime = signature_adaptor
        R2, s = valid_signature
        if R1 != R2:
            # 在标准工作流中，两者的 R 应当相同；若不同则流程有误。
            raise ValueError("R mismatch between adaptor and valid signature")
        t = SchnorrCore._mod_n(s_prime - s)
        return t


if __name__ == "__main__":
    # 演示：生成密钥 -> 适配器签名 -> 验证适配器签名 -> 补全签名 -> 验证补全 -> 提取秘密
    sc = SchnorrCore

    # 1) 生成私钥与公钥
    d = sc._rand_scalar()  # 私钥 d ∈ [1, n-1]
    P = sc.pubkey_gen(d)   # 公钥 P = d*G

    # 2) 构造消息与秘密 t（以及 T = t*G）
    message = b"Demo message for Schnorr adaptor signature"
    t = sc._rand_scalar()
    T = sc.curve.mul_point(t, sc.G)

    # 3) 生成适配器签名 (R, s')
    R_adapt, s_prime = sc.sign_adaptor(message, d, t)
    adaptor_sig = (R_adapt, s_prime)

    # 4) 验证适配器签名：检查 s'*G == R + e*P + T
    ok_adaptor = sc.verify_adaptor(message, P, adaptor_sig, T)
    print(f"Adaptor signature valid? {ok_adaptor}")

    # 5) 使用秘密 t 补全签名：s = s' - t (mod n)
    R_std, s_std = sc.adapt(adaptor_sig, t)
    std_sig = (R_std, s_std)

    # 6) 验证标准 Schnorr 签名：检查 s*G == R + e*P
    ok_std = sc.verify(message, P, std_sig)
    print(f"Standard signature valid? {ok_std}")

    # 7) 从适配器签名与有效签名中提取秘密 t
    t_extracted = sc.extract(adaptor_sig, std_sig)
    print(f"Extracted t equals original? {t_extracted == t}")

    # 断言流程自洽
    assert ok_adaptor, "Adaptor signature verification failed"
    assert ok_std, "Standard signature verification failed"
    assert t_extracted == t, "Extracted secret mismatch"

    # 简要打印关键数据（十六进制/十进制）
    print("---")
    print(f"Private d: {d}")
    print(f"Public P.x: {hex(int(P.x))}")
    print(f"Public P.y: {hex(int(P.y))}")
    print(f"R.x: {hex(int(R_std.x))}")
    print(f"R.y: {hex(int(R_std.y))}")
    print(f"s (std): {s_std}")
    print(f"s' (adapt): {s_prime}")
    print(f"t (secret): {t}")
