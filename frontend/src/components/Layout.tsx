import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Wallet, SwapHorizontal, History, LogOut, Home as HomeIcon, Palette } from 'lucide-react';
import Button from './Button';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation();
  
  // 模拟状态 - 暂时移除store依赖
  const isAuthenticated = false;
  const walletAddress = null;
  const didIdentity = null;

  const handleConnect = () => {
    alert('钱包连接功能（待实现）');
  };

  const handleDisconnect = () => {
    alert('断开连接功能（待实现）');
  };

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900">
      {/* 顶部导航栏 - 移动端风格 */}
      <nav className="bg-white/90 dark:bg-slate-800/90 backdrop-blur-md border-b border-slate-200/50 dark:border-slate-700/50 shadow-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center space-x-2">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-xl flex items-center justify-center shadow-lg">
                <SwapHorizontal className="w-6 h-6 text-white" />
              </div>
              <span className="text-lg font-bold text-slate-900 dark:text-white hidden sm:block">
                跨链代币池
              </span>
            </Link>

            {/* 桌面端导航 */}
            <div className="hidden md:flex space-x-1">
              <Link
                to="/"
                className={`px-4 py-2 rounded-xl font-medium transition-all duration-200 ${
                  isActive('/')
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700'
                }`}
              >
                <HomeIcon className="w-4 h-4 inline mr-1" />
                首页
              </Link>
              <Link
                to="/swap"
                className={`px-4 py-2 rounded-xl font-medium transition-all duration-200 ${
                  isActive('/swap')
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700'
                }`}
              >
                跨链交换
              </Link>
              <Link
                to="/history"
                className={`px-4 py-2 rounded-xl font-medium transition-all duration-200 ${
                  isActive('/history')
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700'
                }`}
              >
                <History className="w-4 h-4 inline mr-1" />
                历史
              </Link>
              <Link
                to="/styles"
                className={`px-4 py-2 rounded-xl font-medium transition-all duration-200 ${
                  isActive('/styles')
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700'
                }`}
              >
                <Palette className="w-4 h-4 inline mr-1" />
                样式
              </Link>
            </div>

            {/* 钱包连接按钮 */}
            <div className="flex items-center">
              {isAuthenticated && didIdentity ? (
                <div className="flex items-center space-x-2">
                  <div className="text-right hidden sm:block">
                    <div className="text-sm font-medium text-slate-900 dark:text-white">
                      {walletAddress?.slice(0, 6)}...{walletAddress?.slice(-4)}
                    </div>
                  </div>
                  <Button variant="secondary" size="sm" onClick={handleDisconnect}>
                    <LogOut className="w-4 h-4" />
                  </Button>
                </div>
              ) : (
                <Button variant="primary" size="sm" onClick={handleConnect}>
                  <Wallet className="w-4 h-4 mr-1" />
                  <span className="hidden sm:inline">连接钱包</span>
                </Button>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* 主内容区域 */}
      <main className="flex-1 pb-20 md:pb-0">
        {children}
      </main>

      {/* 移动端底部导航栏 - App风格 */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 bg-white/95 dark:bg-slate-800/95 backdrop-blur-md border-t border-slate-200/50 dark:border-slate-700/50 shadow-lg z-50">
        <div className="flex justify-around items-center h-16">
          <Link
            to="/"
            className={`flex flex-col items-center justify-center flex-1 h-full transition-colors ${
              isActive('/')
                ? 'text-primary-600 dark:text-primary-400'
                : 'text-slate-500 dark:text-slate-400'
            }`}
          >
            <HomeIcon className="w-5 h-5 mb-1" />
            <span className="text-xs">首页</span>
          </Link>
          <Link
            to="/swap"
            className={`flex flex-col items-center justify-center flex-1 h-full transition-colors ${
              isActive('/swap')
                ? 'text-primary-600 dark:text-primary-400'
                : 'text-slate-500 dark:text-slate-400'
            }`}
          >
            <SwapHorizontal className="w-5 h-5 mb-1" />
            <span className="text-xs">交换</span>
          </Link>
          <Link
            to="/history"
            className={`flex flex-col items-center justify-center flex-1 h-full transition-colors ${
              isActive('/history')
                ? 'text-primary-600 dark:text-primary-400'
                : 'text-slate-500 dark:text-slate-400'
            }`}
          >
            <History className="w-5 h-5 mb-1" />
            <span className="text-xs">历史</span>
          </Link>
          <Link
            to="/styles"
            className={`flex flex-col items-center justify-center flex-1 h-full transition-colors ${
              isActive('/styles')
                ? 'text-primary-600 dark:text-primary-400'
                : 'text-slate-500 dark:text-slate-400'
            }`}
          >
            <Palette className="w-5 h-5 mb-1" />
            <span className="text-xs">样式</span>
          </Link>
        </div>
      </div>

      {/* 桌面端页脚 */}
      <footer className="hidden md:block bg-white/50 dark:bg-slate-800/50 border-t border-slate-200/50 dark:border-slate-700/50 py-4">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-sm text-slate-500 dark:text-slate-400">
          <p>跨链代币池系统 - 基于HTLC的原子性跨链交换</p>
        </div>
      </footer>
    </div>
  );
}
