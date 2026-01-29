# 跨链代币池前端客户端

这是一个现代化的跨链代币池前端应用，支持多链跨链交换、DID身份验证等功能。

## 功能特性

- ✅ **多链支持**: 支持以太坊、BSC、Polygon、Arbitrum等多个区块链网络
- ✅ **跨链模式选择**: 支持中继链模式和公证人模式
- ✅ **DID身份验证**: 基于以太坊地址的去中心化身份验证
- ✅ **钱包连接**: 支持MetaMask等Web3钱包
- ✅ **交易历史**: 查看和管理跨链交易历史
- ✅ **实时状态**: 实时监控跨链交易状态
- ✅ **美观界面**: 现代化的UI设计，支持深色模式

## 技术栈

- **React 18** - UI框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Tailwind CSS** - 样式框架
- **Ethers.js** - 区块链交互
- **Zustand** - 状态管理
- **React Router** - 路由管理

## 安装和运行

### 前置要求

- Node.js 18+
- npm 或 yarn
- 运行中的后端API服务（默认端口5000）

### 安装依赖

```bash
cd frontend
npm install
```

### 配置环境变量

创建 `.env` 文件：

```env
VITE_API_URL=http://localhost:5000/api
```

### 启动开发服务器

```bash
npm run dev
```

应用将在 http://localhost:3000 启动

### 构建生产版本

```bash
npm run build
```

构建文件将输出到 `dist` 目录

## 使用说明

### 1. 连接钱包

1. 点击右上角的"连接钱包"按钮
2. 选择MetaMask或其他Web3钱包
3. 确认连接请求
4. 系统会自动创建DID身份

### 2. 发起跨链交换

1. 导航到"跨链交换"页面
2. 选择跨链模式（中继链或公证人）
3. 选择源链和目标链
4. 输入接收地址和金额
5. 点击"发起跨链交换"

### 3. 查看交易历史

1. 导航到"历史记录"页面
2. 查看所有跨链交易
3. 点击"刷新"按钮更新交易状态
4. 点击"查看交易"链接在区块链浏览器中查看详情

## 项目结构

```
frontend/
├── src/
│   ├── components/      # React组件
│   │   ├── Layout.tsx
│   │   ├── ChainSelector.tsx
│   │   └── ModeSelector.tsx
│   ├── pages/          # 页面组件
│   │   ├── Home.tsx
│   │   ├── Swap.tsx
│   │   └── History.tsx
│   ├── services/       # 服务层
│   │   ├── api.ts      # API调用
│   │   ├── did.ts      # DID身份验证
│   │   └── web3.ts     # Web3交互
│   ├── store/          # 状态管理
│   │   └── useStore.ts
│   ├── types/          # TypeScript类型
│   │   └── index.ts
│   ├── App.tsx         # 主应用组件
│   ├── main.tsx        # 入口文件
│   └── index.css       # 全局样式
├── public/             # 静态资源
├── index.html          # HTML模板
├── package.json        # 依赖配置
├── tsconfig.json       # TypeScript配置
├── vite.config.ts      # Vite配置
└── tailwind.config.js  # Tailwind配置
```

## DID身份验证

系统使用基于以太坊地址的DID（去中心化身份）系统：

- **DID格式**: `did:ethr:0x...`
- **身份证明**: 通过钱包签名创建身份证明
- **本地存储**: DID信息存储在浏览器本地存储中
- **自动验证**: 连接钱包时自动创建和验证DID

## 跨链模式

### 中继链模式
- 使用HTLC（哈希时间锁合约）机制
- 通过中继链实现跨链原子交换
- 无需信任第三方

### 公证人模式
- 通过可信公证人节点验证和执行
- 适合需要更高信任度的场景
- 支持更复杂的跨链逻辑

## 开发说明

### 添加新链

1. 在后端配置中添加新链
2. 前端会自动从API加载链配置
3. 在 `ChainSelector` 组件中添加链图标（可选）

### 自定义主题

修改 `tailwind.config.js` 中的颜色配置：

```javascript
theme: {
  extend: {
    colors: {
      primary: {
        // 自定义主色调
      }
    }
  }
}
```

## 故障排除

### 钱包连接失败
- 确保已安装MetaMask或其他Web3钱包
- 检查浏览器是否允许钱包扩展运行
- 尝试刷新页面

### API请求失败
- 检查后端服务是否运行
- 确认 `VITE_API_URL` 配置正确
- 查看浏览器控制台的错误信息

### 交易失败
- 检查账户余额是否充足
- 确认网络连接正常
- 查看交易详情中的错误信息

## 许可证

MIT
