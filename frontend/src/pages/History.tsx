import { useEffect, useState } from 'react';
import { RefreshCw, ExternalLink, Clock, CheckCircle, XCircle } from 'lucide-react';
import { useStore } from '../store/useStore';
import { apiService } from '../services/api';
import { web3Service } from '../services/web3';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';

export default function History() {
  const { activeSwaps, swapHistory, updateSwapStatus, isAuthenticated } = useStore();
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState<Record<string, boolean>>({});

  const allSwaps = [...activeSwaps, ...swapHistory];

  useEffect(() => {
    if (isAuthenticated) {
      loadSwaps();
    }
  }, [isAuthenticated]);

  const loadSwaps = async () => {
    setLoading(true);
    try {
      const { active_swaps } = await apiService.getActiveSwaps();
      // 更新活跃交换状态
      active_swaps.forEach((swap) => {
        updateSwapStatus(swap.swap_id, swap);
      });
    } catch (error) {
      console.error('加载交换记录失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const refreshSwap = async (swapId: string) => {
    setRefreshing({ ...refreshing, [swapId]: true });
    try {
      const status = await apiService.getSwapStatus(swapId);
      updateSwapStatus(swapId, status);
    } catch (error) {
      console.error('刷新交换状态失败:', error);
    } finally {
      setRefreshing({ ...refreshing, [swapId]: false });
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'refunded':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'initiated':
      case 'pending':
        return <Clock className="w-5 h-5 text-yellow-500" />;
      default:
        return <Clock className="w-5 h-5 text-slate-400" />;
    }
  };

  const getStatusText = (status: string) => {
    const statusMap: Record<string, string> = {
      initiated: '已发起',
      pending: '处理中',
      completed: '已完成',
      refunded: '已退款',
    };
    return statusMap[status] || status;
  };

  const getExplorerUrl = (chain: string, txHash?: string) => {
    if (!txHash) return null;
    const explorers: Record<string, string> = {
      ethereum: `https://etherscan.io/tx/${txHash}`,
      bsc: `https://bscscan.com/tx/${txHash}`,
      polygon: `https://polygonscan.com/tx/${txHash}`,
      arbitrum: `https://arbiscan.io/tx/${txHash}`,
    };
    return explorers[chain] || null;
  };

  if (!isAuthenticated) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="card text-center">
          <p className="text-slate-600 dark:text-slate-300">
            请先连接钱包以查看交易历史
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white">交易历史</h1>
        <button
          onClick={loadSwaps}
          disabled={loading}
          className="btn-secondary flex items-center space-x-2"
        >
          <RefreshCw className={clsx('w-4 h-4', loading && 'animate-spin')} />
          <span>刷新</span>
        </button>
      </div>

      {loading && allSwaps.length === 0 ? (
        <div className="card text-center py-12">
          <RefreshCw className="w-12 h-12 text-slate-400 mx-auto mb-4 animate-spin" />
          <p className="text-slate-600 dark:text-slate-300">加载中...</p>
        </div>
      ) : allSwaps.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-slate-600 dark:text-slate-300">暂无交易记录</p>
        </div>
      ) : (
        <div className="space-y-4">
          {allSwaps.map((swap) => (
            <div key={swap.swap_id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-4">
                    {getStatusIcon(swap.status)}
                    <div>
                      <h3 className="font-semibold text-slate-900 dark:text-white">
                        {getStatusText(swap.status)}
                      </h3>
                      <p className="text-sm text-slate-500 dark:text-slate-400">
                        ID: {swap.swap_id.slice(0, 16)}...
                      </p>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-4 mb-4">
                    <div>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mb-1">源链</p>
                      <p className="font-medium text-slate-900 dark:text-white">
                        {swap.source_chain}
                      </p>
                      {swap.source_tx_hash && (
                        <a
                          href={getExplorerUrl(swap.source_chain, swap.source_tx_hash) || '#'}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm text-primary-600 dark:text-primary-400 hover:underline inline-flex items-center space-x-1 mt-1"
                        >
                          <span>查看交易</span>
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                    <div>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mb-1">目标链</p>
                      <p className="font-medium text-slate-900 dark:text-white">
                        {swap.target_chain}
                      </p>
                      {swap.target_tx_hash && (
                        <a
                          href={getExplorerUrl(swap.target_chain, swap.target_tx_hash) || '#'}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm text-primary-600 dark:text-primary-400 hover:underline inline-flex items-center space-x-1 mt-1"
                        >
                          <span>查看交易</span>
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                    <div>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mb-1">金额</p>
                      <p className="font-medium text-slate-900 dark:text-white">
                        {web3Service.formatAmount(swap.amount)}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mb-1">接收地址</p>
                      <p className="font-medium text-slate-900 dark:text-white font-mono text-sm">
                        {web3Service.formatAddress(swap.recipient)}
                      </p>
                    </div>
                  </div>

                  {swap.created_at && (
                    <p className="text-sm text-slate-500 dark:text-slate-400">
                      创建时间:{' '}
                      {format(new Date(swap.created_at), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                    </p>
                  )}
                </div>

                <div className="ml-4">
                  <button
                    onClick={() => refreshSwap(swap.swap_id)}
                    disabled={refreshing[swap.swap_id]}
                    className="btn-secondary flex items-center space-x-2"
                  >
                    <RefreshCw
                      className={clsx(
                        'w-4 h-4',
                        refreshing[swap.swap_id] && 'animate-spin'
                      )}
                    />
                    <span>刷新</span>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

import clsx from 'clsx';
