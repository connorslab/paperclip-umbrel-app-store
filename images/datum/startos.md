# Paperclip DATUM

On **Status**, choose **View Paperclip payouts** while connected to Paperclip Pool. The button appears once a connected miner has an accepted share and hides after three minutes without accepted work. Sign in with the dashboard credentials, then choose a payout address to open the pool site. Miners that override the gateway address are listed by their login address. The graph records while Status is visible. Dashed lines bridge missing samples and red marks show measured zeroes.

Install one supported XBT node and let it sync. Use the PaulsCode Bitcoin Knots (BLAKE2b) Companion or Horizon or Kilombino Knots for XBT (29.5.1 revision 4 or later in the 29.5.1 series). If both are installed, DATUM uses the Companion even while it is restarting. Ordinary Bitcoin Core and SHA256 Knots cannot supply XBT work.

Use **Set Payout Address** to supply a Bitcoin address you control before starting. No payout address is bundled.

Connect a compatible BLAKE2b ASIC to the Stratum address shown by StartOS. The preferred port is 23338. Check the assigned port if another service uses it. Open the dashboard through StartOS and use the service actions to edit settings. The Config tab is read-only on StartOS. Use the dashboard password for protected pages.

New installations prefer Paperclip Pool at `pool.paperclip-xbt.xyz:28915`. If the pool goes offline, DATUM can serve solo work from your node. Solo blocks pay your configured address. Enable **Pooled Mining Only** in **DATUM Pool** to stop serving work instead. Clear **Pool Host** and leave that switch off for solo mining. Check the operator’s public key when changing pools.

The status, client, thread and coinbaser pages refresh every 15 seconds while visible. Status charts the total hashrate reported by DATUM for up to 24 hours in this browser. Only readings collected while Status is open are plotted. Turn off auto-refresh to inspect a snapshot. The dashboard does not refresh Config while you edit.

Built from [PaulsCode DATUM](https://github.com/paulscode/datum-blake2b-startos). The [Paperclip sources](https://github.com/connorslab/paperclip-umbrel-app-store/tree/main/images/datum) pin the wrapper and gateway revisions.
