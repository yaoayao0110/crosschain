export interface Chain {
  name: string;
  chainId: number;
  nativeSymbol: string;
  rpcUrl?: string;
  contractAddress?: string;
  blockTime: number;
}

export interface CrossChainMode {
  id: 'relay' | 'notary';
  name: string;
  description: string;
  icon: string;
}

export interface DIDIdentity {
  did: string;
  address: string;
  publicKey: string;
  verified: boolean;
  createdAt: string;
}

export interface SwapRequest {
  sourceChain: string;
  targetChain: string;
  mode: 'relay' | 'notary';
  sender: string;
  recipient: string;
  amount: string;
  timeLockBlocks?: number;
}

export interface SwapStatus {
  swap_id: string;
  status: 'initiated' | 'completed' | 'refunded' | 'pending';
  source_chain: string;
  target_chain: string;
  sender: string;
  recipient: string;
  amount: string;
  hash_lock?: string;
  time_lock?: number;
  created_at?: string;
  source_tx_hash?: string;
  target_tx_hash?: string;
}

export interface Balance {
  address: string;
  chain: string;
  native_balance: string;
  token_balance: string;
  native_symbol: string;
}

export interface ChainConfig {
  name: string;
  chain_id: number;
  native_symbol: string;
  contract_address: string;
  block_time: number;
}
