import { Link } from 'react-router-dom';
import { ArrowRight, Shield, Zap, Globe, Wallet, SwapHorizontal } from 'lucide-react';
import Button from '../components/Button';

export default function Home() {
  const isAuthenticated = false;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 md:py-12">
      {/* Hero Section - 移动端优化 */}
      <div className="text-center mb-12 md:mb-16 animate-fade-in">
        <div className="inline-block mb-4">
          <div className="w-20 h-20 md:w-24 md:h-24 bg-gradient-to-br from-primary-500 to-purple-600 rounded-3xl flex items-center justify-center mx-auto shadow-2xl mb-4">
            <Shield className="w-10 h-10 md:w-12 md:h-12 text-white" />
          </div>
        </div>
        <h1 className="text-4xl md:text-6xl font-bold text-gradient mb-4">
          跨链代币池
        </h1>
        <p className="text-lg md:text-2xl text-slate-600 dark:text-slate-300 mb-4 px-4">
          安全、快速、去中心化的跨链资产交换平台
        </p>
        {!isAuthenticated && (
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-6">
            请先连接钱包以开始使用
          </p>
        )}
        <div className="flex flex-col sm:flex-row justify-center gap-4 px-4">
          <Link to="/swap" className="w-full sm:w-auto">
            <Button variant="primary" size="lg" className="w-full sm:w-auto shadow-glow">
              <span>开始跨链交换</span>
              <ArrowRight className="w-5 h-5 ml-2" />
            </Button>
          </Link>
          <Link to="/styles" className="w-full sm:w-auto">
            <Button variant="outline" size="lg" className="w-full sm:w-auto">
              查看样式
            </Button>
          </Link>
        </div>
      </div>

      {/* Features - 移动端卡片布局 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8 mb-12 md:mb-16">
        <div className="card text-center animate-slide-up" style={{ animationDelay: '0.1s' }}>
          <div className="w-16 h-16 bg-gradient-to-br from-primary-500 to-primary-600 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <h3 className="text-xl font-semibold text-slate-900 dark:text-white mb-2">
            安全可靠
          </h3>
          <p className="text-slate-600 dark:text-slate-300 text-sm">
            基于HTLC机制，确保跨链交易的原子性，要么全部成功，要么全部失败
          </p>
        </div>

        <div className="card text-center animate-slide-up" style={{ animationDelay: '0.2s' }}>
          <div className="w-16 h-16 bg-gradient-to-br from-yellow-500 to-orange-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
            <Zap className="w-8 h-8 text-white" />
          </div>
          <h3 className="text-xl font-semibold text-slate-900 dark:text-white mb-2">
            快速高效
          </h3>
          <p className="text-slate-600 dark:text-slate-300 text-sm">
            支持多种跨链模式，中继链和公证人模式，满足不同场景需求
          </p>
        </div>

        <div className="card text-center animate-slide-up" style={{ animationDelay: '0.3s' }}>
          <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
            <Globe className="w-8 h-8 text-white" />
          </div>
          <h3 className="text-xl font-semibold text-slate-900 dark:text-white mb-2">
            多链支持
          </h3>
          <p className="text-slate-600 dark:text-slate-300 text-sm">
            支持以太坊、BSC、Polygon、Arbitrum等多个主流区块链网络
          </p>
        </div>
      </div>

      {/* How it works - 移动端优化 */}
      <div className="card">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
          工作原理
        </h2>
        <div className="space-y-4">
          {[
            { step: 1, title: '选择链和模式', desc: '选择源链和目标链，以及跨链方式（中继链或公证人模式）' },
            { step: 2, title: 'DID身份验证', desc: '使用去中心化身份（DID）进行身份验证，确保交易安全' },
            { step: 3, title: '发起跨链交易', desc: '在源链上锁定资产，系统自动在目标链上释放等值资产' },
            { step: 4, title: '完成交易', desc: '通过HTLC机制自动完成跨链交换，确保原子性' },
          ].map((item) => (
            <div key={item.step} className="flex items-start space-x-4">
              <div className="flex-shrink-0 w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-600 text-white rounded-xl flex items-center justify-center font-bold shadow-lg">
                {item.step}
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-slate-900 dark:text-white mb-1">
                  {item.title}
                </h3>
                <p className="text-slate-600 dark:text-slate-300 text-sm">
                  {item.desc}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 快速操作卡片 */}
      <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Link to="/swap" className="card hover:scale-105 transition-transform cursor-pointer">
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-primary-100 dark:bg-primary-900 rounded-xl flex items-center justify-center">
              <SwapHorizontal className="w-6 h-6 text-primary-600 dark:text-primary-400" />
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white">立即交换</h3>
              <p className="text-sm text-slate-500 dark:text-slate-400">开始跨链资产交换</p>
            </div>
            <ArrowRight className="w-5 h-5 text-slate-400 ml-auto" />
          </div>
        </Link>
        <div className="card hover:scale-105 transition-transform cursor-pointer" onClick={() => alert('钱包连接功能待实现')}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-green-100 dark:bg-green-900 rounded-xl flex items-center justify-center">
              <Wallet className="w-6 h-6 text-green-600 dark:text-green-400" />
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white">连接钱包</h3>
              <p className="text-sm text-slate-500 dark:text-slate-400">使用MetaMask连接</p>
            </div>
            <ArrowRight className="w-5 h-5 text-slate-400 ml-auto" />
          </div>
        </div>
      </div>
    </div>
  );
}
