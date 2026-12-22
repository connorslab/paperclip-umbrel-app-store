# BasicSwap on Umbrel

The beta runs on Intel and AMD x86-64 Umbrels and supports atomic swaps between XBT and BTC, XMR, LTC, ETH or USDC on Arc. Your Umbrel holds the wallet keys and swap records. Public offers travel over Nostr relays. BTC and XBT start with public Electrum and support local servers. LTC uses remote Electrum, and the local Monero wallet scans through a remote HTTPS daemon. The internal Particl wallet stays offline at genesis.

## Open the app

1. Install **BasicSwap** from the Paperclip community store and open it from your Umbrel dashboard.
2. In the app menu, choose **Show default credentials**. Enter that password on the BasicSwap sign-in page. This unlocks the wallets for all signed-in users and lets enabled trading automation resume.
3. Open **Wallets** and check your connections before funding. Wait for the Monero wallet to catch up with its daemon.

After a restart the wallets stay locked until you sign in again or unlock them manually. If you previously set a separate website password, sign in with it, then use the default Umbrel app password or your wallet encryption password at **Unlock BasicSwap**.

For a custom LAN DNS alias, point the name to your Umbrel and add that exact hostname on a line in `/data/basicswap-dns-aliases` using the BasicSwap app terminal. For example, enter `echo 'node.home.arpa' >> /data/basicswap-dns-aliases`, then open `http://node.home.arpa:38182/`. The gateway reads the file on each request. The device hostname, its short name, its advertised mDNS name and its configured LAN IP work automatically.

## BTC and XBT connections

Inside BasicSwap, `localhost`, `127.0.0.1`, and `::1` refer to the app container. Choose the matching Fulcrum or Electrs preset for an installed Umbrel indexer. For a custom Electrum server, use its reachable LAN address and exported Electrum port in the native coin settings. Confirm the transport on that server: `:s` selects TLS and `:t` selects plain TCP. A port number alone selects TLS on ordinary LAN hosts.

1. Open **Settings → Wallet connections and backup password**. Each coin has its own selector. Existing installs continue with their previous public Electrum settings until you choose another option.
2. For a local index, choose the installed Fulcrum or Electrs variant that indexes that wallet’s chain. For **Local node (RPC)**, expand **Node RPC login** and enter the username and password from the node’s connection settings. Choose a node that supports wallets.
3. Enter the Umbrel app password and select **Verify and save**. BasicSwap checks the chain at the fork height and, for RPC, checks wallet RPC access. A failed check preserves your previous selection.
4. After active swaps finish, restart **BasicSwap** from its Umbrel app menu. For RPC, open the native coin settings, select **Full Node (RPC)** and follow BasicSwap’s migration and restart prompts. To return from active RPC, migrate the coin to **Light Wallet** first, restart BasicSwap, then select the desired Electrum server.

## Outbound Tor

In **Settings → Tor**, select **Enabled** and apply. Finish active swaps and restart **BasicSwap** from its Umbrel menu. Reopen Settings to check the current connection. This starts a private Tor client for the app. Public Electrum, Nostr, and the packaged Monero HTTPS relay can use Tor. Private LAN endpoints can use direct connections. The managed local Electrum presets require direct mode. To switch back, select **Disabled**, apply, and restart the app. If Tor cannot bootstrap and the UI is unavailable, enter `printf 'disabled\n' > /data/orderbook/umbrel-tor` in the BasicSwap server terminal and restart the app. Accessing the UI through an onion address is configured separately in Umbrel.

## Back up and restore

1. Sign in, unlock the wallets as described above, then open **Wallets → Back up wallets → Download encrypted backup**. Save `basicswap-wallet-recovery.asc`.
2. In **Settings → Wallet connections and backup password**, expand **Wallet backup password**, enter the Umbrel app password and select **Show wallet password**. Copy it and select **Hide password**. Store that wallet password separately. It decrypts the file even if your Umbrel becomes unavailable.
3. On a trusted offline device, open the file with an OpenPGP app or run `gpg --decrypt basicswap-wallet-recovery.asc`. Enter the wallet password when prompted. Check that you can read the 24 words in order and the Monero restore height. If the height is missing, a Monero rescan can start at height zero.

For a handwritten backup, run `bsx-admin recovery-phrase` in the private app terminal, confirm the prompt and record the numbered words. These are the master words BasicSwap uses to derive the packaged swap wallets.

Keep an encrypted backup of the entire BasicSwap app data directory. The mounted `data/orderbook/` directory holds wallet files, credentials, the Nostr identity and the swap database, including signed refund data. A seed phrase alone cannot recover an in-progress trade.

For a planned migration, withdraw open offers and finish active swaps. Stop BasicSwap before taking a final backup. Run only one instance with the restored data. After unlocking, check wallet balances, sync heights, and swap history.

## Upgrading an XBT wallet from coin ID 23

The package now uses coin ID 22 for XBT. Before upgrading from ID 23, finish or recover pending XBT swaps and revoke your open XBT offers or let them expire. Make a full service-volume backup. The first startup identifies the old wallet from local records, saves a verified SQLite snapshot beside the database, and keeps the same XBT receive addresses. Create fresh offers once both peers have updated. Public offers from the previous ID cannot identify their chain reliably.

The encrypted recovery download and the terminal recovery screen include the original XBT wallet derivation index for upgraded wallets. Record it with the recovery phrase. A full volume restore preserves it automatically. To recover from words alone, use the original package for that wallet or derive the original BasicSwap wallet root at `44445555h/1h/<saved index>/1` from the Particl master account. Returning to an older release requires the complete pre-update backup.

## Additional XBT markets

On direct connections, BCH, DOGE, DASH, FIRO and PIVX use lightweight public indexes and sign locally. Each trades with XBT in either direction. Use standard transparent deposits. FIRO Spark, mining rewards and staking rewards are unsupported in these wallets. No extra blockchain download is needed.

Public services can associate address or script lookups with your IP. Two sources must agree before spending. Under **Settings → Coins → Backup RPC nodes**, you can add a read-only node to verify a payment if one public source is unavailable. At least one public index must still work. RPC credentials are stored in the service data and may be included in backups. Use a dedicated read-only login.

Keep a full service backup, including the internal wallet, address counters and active swap records. Finish swaps before switching network modes. These five wallets require direct access and do not operate over Tor.
