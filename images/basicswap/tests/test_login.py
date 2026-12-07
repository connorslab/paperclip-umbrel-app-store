import unittest
from unittest.mock import Mock, patch

from basicswap.ui import umbrel_auth


class WalletLoginTest(unittest.TestCase):
    def setUp(self):
        self.owner = "fixture-owner-password"
        self.enterContext(patch.dict("os.environ", APP_PASSWORD=self.owner))
        self.client = Mock()

    def test_custom_website_password_cannot_unlock(self):
        with patch.object(umbrel_auth, "unlock_password") as credential:
            umbrel_auth.unlock_after_login(self.client, "fixture-website-password")
            credential.assert_not_called()
        self.client.unlockWallets.assert_not_called()

    def test_only_read_wallet_password_while_locked(self):
        self.client.isSystemUnlocked.side_effect = [False, True]
        with patch.object(umbrel_auth, "unlock_password", return_value="fixture-wallet") as credential:
            umbrel_auth.unlock_after_login(self.client, self.owner)
            umbrel_auth.unlock_after_login(self.client, self.owner)
        credential.assert_called_once_with(self.owner)
        self.client.unlockWallets.assert_called_once_with("fixture-wallet")

    def test_failed_unlock_can_be_retried(self):
        self.client.isSystemUnlocked.return_value = False
        with patch.object(umbrel_auth, "unlock_password", side_effect=[OSError(), "fixture-wallet"]):
            with self.assertRaises(OSError):
                umbrel_auth.unlock_after_login(self.client, self.owner)
            umbrel_auth.unlock_after_login(self.client, self.owner)
        self.client.unlockWallets.assert_called_once_with("fixture-wallet")
