// Smoke test on a signed-in disposable install. Supply a Playwright storage-state
// file via BSX_BROWSER_STATE and the exact browser URL via BSX_ORIGIN.
const assert = require("node:assert/strict");
const { randomUUID } = require("node:crypto");
const { chromium } = require("playwright");

(async () => {
  const origin = new URL(process.env.BSX_ORIGIN).origin;
  const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN });
  try {
    const context = await browser.newContext({ storageState: process.env.BSX_BROWSER_STATE });
    const page = await context.newPage();
    const url = origin + "/umbrel/wallets";
    for (const button of ["Show wallet password", "Verify and save BTC connection", "Verify and save XBT connection"]) {
      const get = await page.goto(url);
      assert.equal(get.status(), 200);
      const form = page.locator("form").filter({ has: page.getByRole("button", { name: button, exact: true }) });
      if (button === "Show wallet password") await page.getByText("Wallet backup password", { exact: true }).click();
      await form.locator("[name=owner]").fill(randomUUID());
      const [post] = await Promise.all([
        page.waitForResponse(r => r.url() === url && r.request().method() === "POST"),
        form.getByRole("button").click(),
      ]);
      assert.equal(await post.request().headerValue("origin"), origin);
      assert.equal(post.status(), 403);
      // The operator credential check must receive the form. It returns its own
      // error page without revealing a password or saving a wallet setting.
      await page.getByRole("status").getByText(/Enter the default app password/).waitFor();
      assert.equal(await page.locator("input[readonly]").count(), 0);
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
