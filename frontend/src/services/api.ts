import axios from 'axios';
import type { SwapRequest, SwapStatus, Balance, ChainConfig } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  /**
   * 健康检查
   */
  async healthCheck() {
    const response = await api.get('/health');
    return response.data;
  },

  /**
   * 获取配置信息
   */
  async getConfig(): Promise<{
    chains: Record<string, ChainConfig>;
    cross_chain: {
      default_time_lock_blocks: number;
      max_swap_amount: string;
      min_swap_amount: string;
    };
  }> {
    const response = await api.get('/config');
    return response.data;
  },

  /**
   * 获取余额
   */
  async getBalance(chain: string, address: string): Promise<Balance> {
    const response = await api.get(`/balance/${chain}/${address}`);
    return response.data;
  },

  /**
   * 发起跨链交换
   */
  async initiateCrossChain(swapRequest: SwapRequest): Promise<SwapStatus> {
    const response = await api.post('/cross-chain/initiate', {
      source_chain: swapRequest.sourceChain,
      target_chain: swapRequest.targetChain,
      sender: swapRequest.sender,
      recipient: swapRequest.recipient,
      amount: swapRequest.amount,
      time_lock_blocks: swapRequest.timeLockBlocks,
    });
    return response.data;
  },

  /**
   * 完成跨链交换
   */
  async completeCrossChain(swapId: string): Promise<SwapStatus> {
    const response = await api.post(`/cross-chain/complete/${swapId}`);
    return response.data;
  },

  /**
   * 退款跨链交换
   */
  async refundCrossChain(swapId: string): Promise<SwapStatus> {
    const response = await api.post(`/cross-chain/refund/${swapId}`);
    return response.data;
  },

  /**
   * 获取跨链状态
   */
  async getSwapStatus(swapId: string): Promise<SwapStatus> {
    const response = await api.get(`/cross-chain/status/${swapId}`);
    return response.data;
  },

  /**
   * 获取活跃交换
   */
  async getActiveSwaps(): Promise<{
    active_swaps: SwapStatus[];
    count: number;
  }> {
    const response = await api.get('/cross-chain/active');
    return response.data;
  },

  /**
   * 获取汇率
   */
  async getExchangeRate(chain: string) {
    const response = await api.get(`/admin/exchange-rate/${chain}`);
    return response.data;
  },

  /**
   * 获取池信息
   */
  async getPoolInfo(chain: string) {
    const response = await api.get(`/admin/pool-info/${chain}`);
    return response.data;
  },
};
