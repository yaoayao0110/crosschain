import { ethers } from 'ethers';
import type { Chain } from '../types';

/**
 * Web3服务 - 处理区块链连接和交互
 */
export class Web3Service {
  private provider: ethers.BrowserProvider | null = null;
  private signer: ethers.JsonRpcSigner | null = null;
  private currentChain: Chain | null = null;

  /**
   * 连接钱包
   */
  async connectWallet(): Promise<string> {
    if (typeof window.ethereum === 'undefined') {
      throw new Error('请安装MetaMask或其他Web3钱包');
    }

    try {
      this.provider = new ethers.BrowserProvider(window.ethereum);
      const accounts = await this.provider.send('eth_requestAccounts', []);
      
      if (accounts.length === 0) {
        throw new Error('未找到账户');
      }

      this.signer = await this.provider.getSigner();
      const address = await this.signer.getAddress();
      
      // 获取当前链信息
      const network = await this.provider.getNetwork();
      this.currentChain = {
        name: this.getChainName(network.chainId),
        chainId: Number(network.chainId),
        nativeSymbol: 'ETH',
        blockTime: 12,
      };

      return address;
    } catch (error) {
      console.error('连接钱包失败:', error);
      throw error;
    }
  }

  /**
   * 断开钱包连接
   */
  disconnectWallet() {
    this.provider = null;
    this.signer = null;
    this.currentChain = null;
  }

  /**
   * 获取当前账户地址
   */
  async getAddress(): Promise<string | null> {
    if (!this.signer) return null;
    return await this.signer.getAddress();
  }

  /**
   * 获取当前链ID
   */
  async getChainId(): Promise<number | null> {
    if (!this.provider) return null;
    const network = await this.provider.getNetwork();
    return Number(network.chainId);
  }

  /**
   * 切换网络
   */
  async switchNetwork(chainId: number, chainConfig: Chain): Promise<void> {
    if (typeof window.ethereum === 'undefined') {
      throw new Error('请安装MetaMask');
    }

    try {
      await window.ethereum.request({
        method: 'wallet_switchEthereumChain',
        params: [{ chainId: `0x${chainId.toString(16)}` }],
      });
    } catch (switchError: any) {
      // 如果链不存在，尝试添加
      if (switchError.code === 4902 && chainConfig.rpcUrl) {
        await window.ethereum.request({
          method: 'wallet_addEthereumChain',
          params: [
            {
              chainId: `0x${chainId.toString(16)}`,
              chainName: chainConfig.name,
              nativeCurrency: {
                name: chainConfig.nativeSymbol,
                symbol: chainConfig.nativeSymbol,
                decimals: 18,
              },
              rpcUrls: [chainConfig.rpcUrl],
            },
          ],
        });
      } else {
        throw switchError;
      }
    }
  }

  /**
   * 获取Signer
   */
  getSigner(): ethers.JsonRpcSigner | null {
    return this.signer;
  }

  /**
   * 获取Provider
   */
  getProvider(): ethers.BrowserProvider | null {
    return this.provider;
  }

  /**
   * 格式化地址
   */
  formatAddress(address: string): string {
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
  }

  /**
   * 格式化金额
   */
  formatAmount(amount: string, decimals: number = 18): string {
    try {
      const formatted = ethers.formatUnits(amount, decimals);
      return parseFloat(formatted).toFixed(4);
    } catch {
      return '0.0000';
    }
  }

  /**
   * 解析金额
   */
  parseAmount(amount: string, decimals: number = 18): string {
    try {
      return ethers.parseUnits(amount, decimals).toString();
    } catch {
      return '0';
    }
  }

  /**
   * 根据链ID获取链名称
   */
  private getChainName(chainId: bigint): string {
    const chainIdMap: Record<number, string> = {
      1: 'ethereum',
      56: 'bsc',
      137: 'polygon',
      42161: 'arbitrum',
      11155111: 'sepolia',
      97: 'bsc-testnet',
      1337: 'localhost',
    };
    return chainIdMap[Number(chainId)] || 'unknown';
  }
}

export const web3Service = new Web3Service();
