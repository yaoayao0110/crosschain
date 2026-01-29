import { ethers } from 'ethers';

/**
 * DID身份验证服务
 * 基于以太坊地址生成DID标识符
 */
export class DIDService {
  /**
   * 从以太坊地址生成DID
   */
  static generateDID(address: string): string {
    // 使用 did:ethr 格式
    return `did:ethr:${address.toLowerCase()}`;
  }

  /**
   * 验证DID格式
   */
  static validateDID(did: string): boolean {
    return /^did:ethr:0x[a-fA-F0-9]{40}$/.test(did);
  }

  /**
   * 从DID提取地址
   */
  static extractAddress(did: string): string | null {
    const match = did.match(/^did:ethr:(0x[a-fA-F0-9]{40})$/);
    return match ? match[1] : null;
  }

  /**
   * 创建身份证明（签名消息）
   */
  static async createIdentityProof(
    signer: ethers.Signer,
    message: string = 'CrossChain Token Pool Identity Verification'
  ): Promise<{
    signature: string;
    address: string;
    message: string;
  }> {
    const address = await signer.getAddress();
    const signature = await signer.signMessage(message);
    
    return {
      signature,
      address,
      message,
    };
  }

  /**
   * 验证身份证明
   */
  static verifyIdentityProof(
    message: string,
    signature: string
  ): string | null {
    try {
      const recoveredAddress = ethers.verifyMessage(message, signature);
      return recoveredAddress;
    } catch (error) {
      console.error('Identity proof verification failed:', error);
      return null;
    }
  }

  /**
   * 生成完整的DID文档
   */
  static generateDIDDocument(address: string, publicKey?: string) {
    const did = this.generateDID(address);
    
    return {
      '@context': 'https://www.w3.org/ns/did/v1',
      id: did,
      verificationMethod: [
        {
          id: `${did}#keys-1`,
          type: 'EcdsaSecp256k1RecoveryMethod2020',
          controller: did,
          blockchainAccountId: `eip155:1:${address}`,
        },
      ],
      authentication: [`${did}#keys-1`],
      assertionMethod: [`${did}#keys-1`],
      created: new Date().toISOString(),
    };
  }

  /**
   * 存储DID到本地存储
   */
  static saveDIDToLocal(did: string, address: string, publicKey?: string) {
    const didDoc = this.generateDIDDocument(address, publicKey);
    localStorage.setItem('did_identity', JSON.stringify({
      did,
      address,
      publicKey,
      didDocument: didDoc,
      verified: true,
      createdAt: new Date().toISOString(),
    }));
  }

  /**
   * 从本地存储加载DID
   */
  static loadDIDFromLocal(): {
    did: string;
    address: string;
    publicKey?: string;
    verified: boolean;
    createdAt: string;
  } | null {
    const stored = localStorage.getItem('did_identity');
    if (!stored) return null;
    
    try {
      return JSON.parse(stored);
    } catch (error) {
      console.error('Failed to load DID from local storage:', error);
      return null;
    }
  }

  /**
   * 清除本地DID
   */
  static clearDIDFromLocal() {
    localStorage.removeItem('did_identity');
  }
}
