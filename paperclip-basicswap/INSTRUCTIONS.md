# BasicSwap on Umbrel

The beta runs on Intel and AMD x86-64 Umbrels and supports atomic swaps between XBT and BTC or XMR. Your Umbrel holds the wallet keys and swap records. Public offers travel over Nostr relays. BTC and XBT use remote Electrum servers, and the local Monero wallet scans through a remote HTTPS daemon. The internal Particl wallet stays offline at genesis.

## Open the app

1. Install **BasicSwap** from the Paperclip community store and open it from your Umbrel dashboard.
2. Choose **Show default credentials** in the app menu. Use the displayed app password to sign in to the BasicSwap website.
3. After installation or a restart, open the Umbrel app terminal, select the **server** container and run the following command to unlock the wallets. It reads the wallet password locally.

   ```sh
   bsx-admin wallet-password | bsx-admin unlock-wallet
   ```

4. Open **Wallets**. Check the BTC and XBT connections and wait for the Monero wallet's scanned height to catch up to the daemon before making a deposit or accepting an offer.

To rotate the website password, unlock the wallets and run `bsx-admin rotate-web-password` in the same terminal. Retrieve the new password with `bsx-admin web-password`. Umbrel continues to display the original default. The separate wallet password protects the wallets.

## Back up and restore

Keep an encrypted backup of the entire BasicSwap app data directory. The mounted `data/orderbook/` directory holds wallet files, credentials, the Nostr identity and the swap database, including signed refund data. A seed phrase alone cannot recover an in-progress trade.

For a planned migration, withdraw open offers and finish active swaps. Stop BasicSwap before taking a final backup. Run only one instance with the restored data. After unlocking, check wallet balances, sync heights, and swap history.
