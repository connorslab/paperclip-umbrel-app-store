# BasicSwap on Umbrel

The beta runs on Intel and AMD x86-64 Umbrels and supports atomic swaps between XBT and BTC, XMR, LTC, ETH or USDC on Arc. Your Umbrel holds the wallet keys and swap records. Public offers travel over Nostr relays. BTC, XBT and LTC use remote Electrum servers, and the local Monero wallet scans through a remote HTTPS daemon. The internal Particl wallet stays offline at genesis.

## Open the app

1. Install **BasicSwap** from the Paperclip community store and open it from your Umbrel dashboard.
2. Choose **Show default credentials** in the app menu. Use the displayed app password to sign in to the BasicSwap website.
3. After installation or a restart, open the Umbrel app terminal, select the **server** container and run the following command to unlock the wallets. It reads the wallet password locally.

   ```sh
   bsx-admin wallet-password | bsx-admin unlock-wallet
   ```

4. Open **Wallets**. Check the connections for the wallets you plan to use and wait for the Monero wallet's scanned height to catch up to the daemon before making a deposit or accepting an offer.

To rotate the website password, unlock the wallets and run `bsx-admin rotate-web-password` in the same terminal. Retrieve the new password with `bsx-admin web-password`. Umbrel continues to display the original default. The separate wallet password protects the wallets.

## Back up and restore

1. Sign in, unlock the wallets as described above, then open **Wallets → Back up wallets → Download encrypted backup**. Save `basicswap-wallet-recovery.asc`.
2. In Umbrel's BasicSwap app terminal, select the **server** container and run `bsx-admin wallet-password`. Store that wallet password separately. It decrypts the file even if your Umbrel becomes unavailable.
3. On a trusted offline device, open the file with an OpenPGP app or run `gpg --decrypt basicswap-wallet-recovery.asc`. Enter the wallet password when prompted. Check that you can read the 24 words in order and the Monero restore height. If the height is missing, a Monero rescan can start at height zero.

For a handwritten backup, run `bsx-admin recovery-phrase` in the private app terminal, confirm the prompt and record the numbered words. These are the master words BasicSwap uses to derive the packaged swap wallets.

Keep an encrypted backup of the entire BasicSwap app data directory. The mounted `data/orderbook/` directory holds wallet files, credentials, the Nostr identity and the swap database, including signed refund data. A seed phrase alone cannot recover an in-progress trade.

For a planned migration, withdraw open offers and finish active swaps. Stop BasicSwap before taking a final backup. Run only one instance with the restored data. After unlocking, check wallet balances, sync heights, and swap history.
