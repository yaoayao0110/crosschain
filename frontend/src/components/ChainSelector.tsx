import { useState } from 'react';
import { ChevronDown, Check } from 'lucide-react';
import type { Chain } from '../types';
import clsx from 'clsx';

interface ChainSelectorProps {
  chains: Chain[];
  selected: Chain | null;
  onSelect: (chain: Chain | null) => void;
  exclude?: Chain | null;
}

export default function ChainSelector({ chains, selected, onSelect, exclude }: ChainSelectorProps) {
  const [isOpen, setIsOpen] = useState(false);

  const availableChains = chains.filter((chain) => chain !== exclude);

  const getChainIcon = (chainName: string) => {
    const icons: Record<string, string> = {
      ethereum: '⛽',
      bsc: '🟡',
      polygon: '🟣',
      arbitrum: '🔵',
    };
    return icons[chainName] || '🔗';
  };

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className={clsx(
          'w-full input flex items-center justify-between',
          !selected && 'text-slate-400 dark:text-slate-500'
        )}
      >
        <span className="flex items-center space-x-2">
          {selected ? (
            <>
              <span>{getChainIcon(selected.name)}</span>
              <span>{selected.name}</span>
              <span className="text-slate-400">({selected.nativeSymbol})</span>
            </>
          ) : (
            <span>选择链</span>
          )}
        </span>
        <ChevronDown className={clsx('w-5 h-5 transition-transform', isOpen && 'transform rotate-180')} />
      </button>

      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-10"
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute z-20 w-full mt-2 bg-white/95 dark:bg-slate-800/95 backdrop-blur-md border-2 border-slate-200 dark:border-slate-700 rounded-xl shadow-2xl max-h-60 overflow-auto animate-slide-up">
            {availableChains.length === 0 ? (
              <div className="px-4 py-3 text-sm text-slate-500 dark:text-slate-400">
                没有可用的链
              </div>
            ) : (
              availableChains.map((chain) => (
                <button
                  key={chain.chainId}
                  type="button"
                  onClick={() => {
                    onSelect(chain);
                    setIsOpen(false);
                  }}
                  className={clsx(
                    'w-full px-4 py-3 text-left flex items-center justify-between',
                    'hover:bg-primary-50 dark:hover:bg-primary-900/20',
                    'transition-all duration-200',
                    'border-b border-slate-100 dark:border-slate-700 last:border-b-0',
                    selected?.chainId === chain.chainId && 'bg-primary-50 dark:bg-primary-900/20'
                  )}
                >
                  <span className="flex items-center space-x-3">
                    <span className="text-2xl">{getChainIcon(chain.name)}</span>
                    <div>
                      <div className="font-semibold text-slate-900 dark:text-white">{chain.name}</div>
                      <div className="text-xs text-slate-500 dark:text-slate-400">
                        {chain.nativeSymbol}
                      </div>
                    </div>
                  </span>
                  {selected?.chainId === chain.chainId && (
                    <Check className="w-5 h-5 text-primary-600 dark:text-primary-400" />
                  )}
                </button>
              ))
            )}
          </div>
        </>
      )}
    </div>
  );
}
