import { useState } from 'react';
import { ArrowRight, AlertCircle, CheckCircle, Check } from 'lucide-react';
import Button from '../components/Button';
import ChainSelector from '../components/ChainSelector';

// 模拟数据
const mockChains = [
  { name: 'ethereum', chainId: 1, nativeSymbol: 'ETH', blockTime: 12 },
  { name: 'bsc', chainId: 56, nativeSymbol: 'BNB', blockTime: 3 },
  { name: 'polygon', chainId: 137, nativeSymbol: 'MATIC', blockTime: 2 },
  { name: 'arbitrum', chainId: 42161, nativeSymbol: 'ETH', blockTime: 1 },
];

export default function Swap() {
  const [sourceChain, setSourceChain] = useState(mockChains[0]);
  const [targetChain, setTargetChain] = useState(mockChains[1]);
  const [selectedMode, setSelectedMode] = useState<'relay' | 'notary'>('relay');
  const [recipient, setRecipient] = useState('');
  const [amount, setAmount] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleSwap = () => {
    setLoading(true);
    setError('');
    setSuccess('');
    
    // 模拟API调用
    setTimeout(() => {
      setLoading(false);
      setSuccess('跨链交换已发起！');
      setAmount('');
      setRecipient('');
    }, 2000);
  };

  return (
    <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-6 md:py-12">
      {/* 页面标题 */}
      <div className="mb-6 md:mb-8">
        <h1 className="text-3xl md:text-4xl font-bold text-slate-900 dark:text-white mb-2">
          跨链交换
        </h1>
        <p className="text-slate-600 dark:text-slate-300 text-sm md:text-base">
          选择源链和目标链，发起安全的跨链资产交换
        </p>
      </div>

      <div className="card space-y-6">
        {/* 跨链模式选择 - 移动端优化 */}
        <div>
          <label className="label">跨链模式</label>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <button
              onClick={() => setSelectedMode('relay')}
              className={`card text-left transition-all duration-300 ${
                selectedMode === 'relay'
                  ? 'ring-2 ring-primary-500 bg-primary-50 dark:bg-primary-900/20 shadow-lg'
                  : 'hover:shadow-md cursor-pointer'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <span className="text-2xl">🔗</span>
                    <h3 className="font-semibold text-slate-900 dark:text-white">中继链模式</h3>
                  </div>
                  <p className="text-sm text-slate-600 dark:text-slate-300">
                    使用HTLC机制，通过中继链实现跨链原子交换
                  </p>
                </div>
                {selectedMode === 'relay' && (
                  <CheckCircle className="w-5 h-5 text-primary-600 dark:text-primary-400 flex-shrink-0" />
                )}
              </div>
            </button>
            <button
              onClick={() => setSelectedMode('notary')}
              className={`card text-left transition-all duration-300 ${
                selectedMode === 'notary'
                  ? 'ring-2 ring-primary-500 bg-primary-50 dark:bg-primary-900/20 shadow-lg'
                  : 'hover:shadow-md cursor-pointer'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <span className="text-2xl">✍️</span>
                    <h3 className="font-semibold text-slate-900 dark:text-white">公证人模式</h3>
                  </div>
                  <p className="text-sm text-slate-600 dark:text-slate-300">
                    通过可信公证人节点验证和执行跨链交易
                  </p>
                </div>
                {selectedMode === 'notary' && (
                  <CheckCircle className="w-5 h-5 text-primary-600 dark:text-primary-400 flex-shrink-0" />
                )}
              </div>
            </button>
          </div>
        </div>

        {/* 源链选择 */}
        <div>
          <label className="label">源链</label>
          <ChainSelector
            chains={mockChains}
            selected={sourceChain}
            onSelect={setSourceChain}
            exclude={targetChain}
          />
          <div className="mt-2 text-sm text-slate-500 dark:text-slate-400 flex items-center justify-between">
            <span>余额: 1.2345 {sourceChain.nativeSymbol}</span>
            <button className="text-primary-600 dark:text-primary-400 text-xs font-medium">
              刷新
            </button>
          </div>
        </div>

        {/* 箭头 - 移动端优化 */}
        <div className="flex justify-center py-2">
          <div className="w-14 h-14 md:w-16 md:h-16 bg-gradient-to-br from-primary-500 to-purple-600 rounded-full flex items-center justify-center shadow-lg animate-pulse-slow">
            <ArrowRight className="w-7 h-7 md:w-8 md:h-8 text-white" />
          </div>
        </div>

        {/* 目标链选择 */}
        <div>
          <label className="label">目标链</label>
          <ChainSelector
            chains={mockChains}
            selected={targetChain}
            onSelect={setTargetChain}
            exclude={sourceChain}
          />
        </div>

        {/* 接收地址 */}
        <div>
          <label className="label">接收地址</label>
          <input
            type="text"
            value={recipient}
            onChange={(e) => setRecipient(e.target.value)}
            placeholder="0x..."
            className="input"
          />
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            请输入目标链上的接收地址
          </p>
        </div>

        {/* 金额 */}
        <div>
          <label className="label">金额</label>
          <div className="flex space-x-2">
            <input
              type="number"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
              placeholder="0.0"
              step="0.0001"
              min="0"
              className="input flex-1 text-lg"
            />
            <span className="px-4 py-3 bg-slate-100 dark:bg-slate-700 rounded-xl text-slate-700 dark:text-slate-300 flex items-center font-semibold min-w-[80px] justify-center">
              {sourceChain.nativeSymbol}
            </span>
          </div>
          <div className="mt-2 flex items-center justify-between">
            <span className="text-sm text-slate-500 dark:text-slate-400">
              可用余额: 1.2345 {sourceChain.nativeSymbol}
            </span>
            <button 
              onClick={() => setAmount('1.2345')}
              className="text-primary-600 dark:text-primary-400 text-xs font-medium"
            >
              最大
            </button>
          </div>
        </div>

        {/* 错误和成功消息 */}
        {error && (
          <div className="bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800 rounded-xl p-4 flex items-start space-x-3 animate-slide-up">
            <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-red-700 dark:text-red-300 flex-1">{error}</p>
          </div>
        )}

        {success && (
          <div className="bg-green-50 dark:bg-green-900/20 border-2 border-green-200 dark:border-green-800 rounded-xl p-4 flex items-start space-x-3 animate-slide-up">
            <CheckCircle className="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-green-700 dark:text-green-300 flex-1">{success}</p>
          </div>
        )}

        {/* 提交按钮 - 移动端全宽 */}
        <div className="pt-4">
          <Button
            variant="primary"
            size="lg"
            onClick={handleSwap}
            isLoading={loading}
            disabled={!sourceChain || !targetChain || !recipient || !amount}
            className="w-full"
          >
            <ArrowRight className="w-5 h-5 mr-2" />
            {loading ? '处理中...' : '发起跨链交换'}
          </Button>
        </div>
      </div>

      {/* 提示信息卡片 */}
      <div className="mt-6 card bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800">
        <div className="flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-blue-900 dark:text-blue-200 mb-1">温馨提示</h3>
            <p className="text-sm text-blue-700 dark:text-blue-300">
              请确保接收地址正确，跨链交易一旦发起将无法撤销。建议先进行小额测试。
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
