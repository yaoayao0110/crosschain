import { create } from 'zustand';
import type { DIDIdentity, SwapStatus, Chain, CrossChainMode } from '../types';
import { DIDService } from '../services/did';
import { web3Service } from '../services/web3';

interface AppState {
  // DID身份
  didIdentity: DIDIdentity | null;
  isAuthenticated: boolean;
  
  // 钱包连接
  walletAddress: string | null;
  isWalletConnected: boolean;
  
  // 链配置
  chains: Chain[];
  selectedSourceChain: Chain | null;
  selectedTargetChain: Chain | null;
  
  // 跨链模式
  crossChainModes: CrossChainMode[];
  selectedMode: CrossChainMode | null;
  
  // 交易状态
  activeSwaps: SwapStatus[];
  swapHistory: SwapStatus[];
  
  // 余额
  balances: Record<string, { native: string; token: string }>;
  
  // Actions
  setDIDIdentity: (identity: DIDIdentity | null) => void;
  authenticateWithWallet: () => Promise<void>;
  disconnect: () => void;
  setChains: (chains: Chain[]) => void;
  setSelectedSourceChain: (chain: Chain | null) => void;
  setSelectedTargetChain: (chain: Chain | null) => void;
  setSelectedMode: (mode: CrossChainMode | null) => void;
  addActiveSwap: (swap: SwapStatus) => void;
  updateSwapStatus: (swapId: string, status: SwapStatus) => void;
  setBalance: (chain: string, native: string, token: string) => void;
}

export const useStore = create<AppState>((set, get) => ({
  // 初始状态
  didIdentity: DIDService.loadDIDFromLocal(),
  isAuthenticated: false,
  walletAddress: null,
  isWalletConnected: false,
  chains: [],
  selectedSourceChain: null,
  selectedTargetChain: null,
  crossChainModes: [
    {
      id: 'relay',
      name: '中继链模式',
      description: '使用HTLC机制，通过中继链实现跨链原子交换',
      icon: '🔗',
    },
    {
      id: 'notary',
      name: '公证人模式',
      description: '通过可信公证人节点验证和执行跨链交易',
      icon: '✍️',
    },
  ],
  selectedMode: null,
  activeSwaps: [],
  swapHistory: [],
  balances: {},

  // Actions
  setDIDIdentity: (identity) => {
    set({ didIdentity: identity, isAuthenticated: !!identity });
    if (identity) {
      DIDService.saveDIDToLocal(identity.did, identity.address, identity.publicKey);
    } else {
      DIDService.clearDIDFromLocal();
    }
  },

  authenticateWithWallet: async () => {
    try {
      const address = await web3Service.connectWallet();
      const signer = web3Service.getSigner();
      
      if (!signer) {
        throw new Error('无法获取签名器');
      }

      // 创建DID身份
      const did = DIDService.generateDID(address);
      const proof = await DIDService.createIdentityProof(signer);
      
      const identity: DIDIdentity = {
        did,
        address,
        publicKey: proof.signature, // 简化处理，实际应使用公钥
        verified: true,
        createdAt: new Date().toISOString(),
      };

      set({
        didIdentity: identity,
        isAuthenticated: true,
        walletAddress: address,
        isWalletConnected: true,
      });

      DIDService.saveDIDToLocal(did, address);
    } catch (error) {
      console.error('身份验证失败:', error);
      throw error;
    }
  },

  disconnect: () => {
    web3Service.disconnectWallet();
    DIDService.clearDIDFromLocal();
    set({
      didIdentity: null,
      isAuthenticated: false,
      walletAddress: null,
      isWalletConnected: false,
      balances: {},
    });
  },

  setChains: (chains) => set({ chains }),

  setSelectedSourceChain: (chain) => set({ selectedSourceChain: chain }),

  setSelectedTargetChain: (chain) => set({ selectedTargetChain: chain }),

  setSelectedMode: (mode) => set({ selectedMode: mode }),

  addActiveSwap: (swap) => {
    const { activeSwaps } = get();
    set({ activeSwaps: [...activeSwaps, swap] });
  },

  updateSwapStatus: (swapId, status) => {
    const { activeSwaps, swapHistory } = get();
    const updatedSwaps = activeSwaps.map((s) =>
      s.swap_id === swapId ? status : s
    );
    
    // 如果交易完成或退款，移到历史记录
    if (status.status === 'completed' || status.status === 'refunded') {
      set({
        activeSwaps: updatedSwaps.filter((s) => s.swap_id !== swapId),
        swapHistory: [...swapHistory, status],
      });
    } else {
      set({ activeSwaps: updatedSwaps });
    }
  },

  setBalance: (chain, native, token) => {
    const { balances } = get();
    set({
      balances: {
        ...balances,
        [chain]: { native, token },
      },
    });
  },
}));
