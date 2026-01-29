import { useState } from 'react';
import { Wallet, ArrowRight, Check, X, RefreshCw, Settings, Trash2, Plus } from 'lucide-react';
import Button from '../components/Button';

export default function StyleDemo() {
  const [loading, setLoading] = useState(false);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-12 text-center">
        <h1 className="text-5xl font-bold text-gradient mb-4">样式展示</h1>
        <p className="text-xl text-slate-600 dark:text-slate-300">
          精美的按钮和UI组件样式库
        </p>
      </div>

      {/* 按钮样式展示 */}
      <div className="space-y-12">
        {/* 主要按钮 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            主要按钮样式
          </h2>
          <div className="flex flex-wrap gap-4">
            <Button variant="primary">
              主要按钮
            </Button>
            <Button variant="primary" isLoading={loading}>
              加载中
            </Button>
            <Button variant="primary" disabled>
              已禁用
            </Button>
            <Button variant="primary" size="lg">
              大按钮
            </Button>
            <Button variant="primary" size="sm">
              小按钮
            </Button>
            <Button variant="primary">
              <Wallet className="w-4 h-4 mr-2" />
              带图标
            </Button>
          </div>
        </section>

        {/* 次要按钮 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            次要按钮样式
          </h2>
          <div className="flex flex-wrap gap-4">
            <Button variant="secondary">
              次要按钮
            </Button>
            <Button variant="secondary" size="lg">
              大尺寸
            </Button>
            <Button variant="secondary" size="sm">
              小尺寸
            </Button>
            <Button variant="secondary">
              <Settings className="w-4 h-4 mr-2" />
              设置
            </Button>
          </div>
        </section>

        {/* 功能按钮 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            功能按钮
          </h2>
          <div className="flex flex-wrap gap-4">
            <Button variant="success">
              <Check className="w-4 h-4 mr-2" />
              成功
            </Button>
            <Button variant="danger">
              <X className="w-4 h-4 mr-2" />
              危险
            </Button>
            <Button variant="outline">
              轮廓按钮
            </Button>
            <Button variant="icon">
              <Plus className="w-5 h-5" />
            </Button>
            <Button variant="icon">
              <RefreshCw className="w-5 h-5" />
            </Button>
            <Button variant="icon">
              <Trash2 className="w-5 h-5" />
            </Button>
          </div>
        </section>

        {/* 卡片样式 */}
        <section>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            卡片样式
          </h2>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="card">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                标准卡片
              </h3>
              <p className="text-slate-600 dark:text-slate-300">
                带有阴影和边框的标准卡片样式，支持悬停效果
              </p>
            </div>
            <div className="card-gradient">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                渐变卡片
              </h3>
              <p className="text-slate-600 dark:text-slate-300">
                带有渐变背景的卡片样式
              </p>
            </div>
            <div className="glass card">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                玻璃态卡片
              </h3>
              <p className="text-slate-600 dark:text-slate-300">
                毛玻璃效果的卡片样式
              </p>
            </div>
          </div>
        </section>

        {/* 输入框样式 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            输入框样式
          </h2>
          <div className="space-y-4 max-w-md">
            <div>
              <label className="label">标准输入框</label>
              <input
                type="text"
                placeholder="请输入内容..."
                className="input"
              />
            </div>
            <div>
              <label className="label">成功状态</label>
              <input
                type="text"
                value="验证通过"
                className="input input-success"
                readOnly
              />
            </div>
            <div>
              <label className="label">错误状态</label>
              <input
                type="text"
                value="输入错误"
                className="input input-error"
                readOnly
              />
            </div>
          </div>
        </section>

        {/* 徽章样式 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            徽章样式
          </h2>
          <div className="flex flex-wrap gap-3">
            <span className="badge badge-primary">主要</span>
            <span className="badge badge-success">成功</span>
            <span className="badge badge-warning">警告</span>
            <span className="badge badge-danger">危险</span>
          </div>
        </section>

        {/* 按钮组合示例 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            实际应用示例
          </h2>
          <div className="space-y-6">
            {/* 钱包连接按钮 */}
            <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl">
              <div>
                <p className="font-semibold text-slate-900 dark:text-white">连接钱包</p>
                <p className="text-sm text-slate-500 dark:text-slate-400">使用MetaMask连接</p>
              </div>
              <Button variant="primary">
                <Wallet className="w-4 h-4 mr-2" />
                连接钱包
              </Button>
            </div>

            {/* 操作按钮组 */}
            <div className="flex items-center gap-3">
              <Button variant="primary" size="lg" className="flex-1">
                <ArrowRight className="w-5 h-5 mr-2" />
                发起跨链交换
              </Button>
              <Button variant="secondary">
                <RefreshCw className="w-4 h-4" />
              </Button>
            </div>

            {/* 确认对话框按钮 */}
            <div className="flex justify-end gap-3">
              <Button variant="secondary">取消</Button>
              <Button variant="danger">确认删除</Button>
              <Button variant="success">确认操作</Button>
            </div>
          </div>
        </section>

        {/* 动画效果 */}
        <section className="card">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
            动画效果
          </h2>
          <div className="flex flex-wrap gap-4">
            <Button variant="primary" className="animate-fade-in">
              淡入动画
            </Button>
            <Button variant="primary" className="animate-slide-up">
              滑入动画
            </Button>
            <Button variant="primary" className="animate-scale-in">
              缩放动画
            </Button>
            <Button
              variant="primary"
              onClick={() => setLoading(!loading)}
            >
              {loading ? '停止加载' : '开始加载'}
            </Button>
          </div>
        </section>
      </div>
    </div>
  );
}
