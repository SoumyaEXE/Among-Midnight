// Midnight providers wiring (spec §8.2) — testnet mode only; mock mode never
// imports any @midnight-ntwrk package.
//
// Aligned with the installed @midnight-ntwrk/* 4.1.1 typings:
//   * setNetworkId(id: string)
//   * indexerPublicDataProvider(queryURL, subscriptionURL)
//   * new NodeZkConfigProvider(directory)
//   * httpClientProofProvider(url, zkConfigProvider)
//   * levelPrivateStateProvider({ privateStoragePasswordProvider, accountId })
//
// VERIFY-AGAINST-DOCS (Phase 2 task): the headless deployer wallet. wallet-sdk
// 1.0.0 is a modular facade (shielded/unshielded/dust/hd); copy the exact
// wallet-from-seed helper from the current example-bboard (its testkit wiring)
// and finish buildWallet() below. Everything else here is ready.

import type { Config } from './config.js';

export interface Providers {
  midnight: any;                       // provider bundle passed to deploy/find/call
  health(): Promise<{
    proofServer: 'up' | 'down' | 'n/a';
    indexer: 'up' | 'down' | 'n/a';
    walletAddress: string;
    balanceTDust: string;
  }>;
}

const MANAGED_DIR = new URL('../contract/src/managed/shadow_ledger', import.meta.url).pathname;

// VERIFY-AGAINST-DOCS: transcribe from example-bboard's wallet helper.
// Must return: { walletProvider, midnightProvider, address, balance } built
// from the 64-hex MN_DEPLOYER_SEED, synced against indexer/node/proof server.
async function buildWallet(cfg: Config): Promise<{
  walletProvider: any; midnightProvider: any; address: string; balance: bigint;
}> {
  const walletSdk: any = await import('@midnight-ntwrk/wallet-sdk');
  void walletSdk;
  throw new Error(
    'testnet wallet wiring is a VERIFY-AGAINST-DOCS task: transcribe the ' +
    'wallet-from-seed helper from the current midnightntwrk/example-bboard ' +
    'into buildWallet() in src/providers.ts (wallet-sdk 1.0.0 facade API), ' +
    'then remove this throw. Until then use MN_MODE=mock.');
}

export async function buildProviders(
  cfg: Config,
  log: { info: (o: unknown, m?: string) => void; warn: (o: unknown, m?: string) => void },
): Promise<Providers> {
  const { setNetworkId } = await import('@midnight-ntwrk/midnight-js-network-id');
  // NetworkId is a plain string in 4.1.1; docs quickstart gives the exact value.
  setNetworkId(cfg.MN_NETWORK_ID);

  const { indexerPublicDataProvider } = await import('@midnight-ntwrk/midnight-js-indexer-public-data-provider');
  const { NodeZkConfigProvider } = await import('@midnight-ntwrk/midnight-js-node-zk-config-provider');
  const { httpClientProofProvider } = await import('@midnight-ntwrk/midnight-js-http-client-proof-provider');
  const { levelPrivateStateProvider } = await import('@midnight-ntwrk/midnight-js-level-private-state-provider');

  const publicDataProvider = indexerPublicDataProvider(cfg.MN_INDEXER_URL, cfg.MN_INDEXER_WS_URL);
  const zkConfigProvider = new NodeZkConfigProvider(MANAGED_DIR);
  const proofProvider = httpClientProofProvider(cfg.MN_PROOF_SERVER_URL, zkConfigProvider as any);

  const { walletProvider, midnightProvider, address, balance } = await buildWallet(cfg);
  log.info({ walletAddress: address, balanceTDust: String(balance) }, 'deployer wallet ready');
  if (balance === 0n) {
    throw new Error(`deployer balance is 0 — fund ${address} via the testnet faucet`);
  }

  const privateStateProvider = levelPrivateStateProvider({
    privateStoragePasswordProvider: async () => cfg.MN_DEPLOYER_SEED,
    accountId: address,
  } as any);

  const midnight = {
    publicDataProvider,
    zkConfigProvider,
    proofProvider,
    privateStateProvider,
    walletProvider,
    midnightProvider,
  };

  const ping = async (url: string): Promise<'up' | 'down'> => {
    try {
      const res = await fetch(url, { signal: AbortSignal.timeout(3000) });
      return res.status < 500 ? 'up' : 'down';
    } catch {
      return 'down';
    }
  };

  return {
    midnight,
    health: async () => ({
      proofServer: await ping(cfg.MN_PROOF_SERVER_URL),
      indexer: await ping(cfg.MN_INDEXER_URL),
      walletAddress: address,
      balanceTDust: String(balance),
    }),
  };
}
