import puppeteer from "puppeteer-core";
import { readFileSync } from "node:fs";
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_BIN,
  headless: "shell",
  args: ["--disable-background-networking"],
});
try {
  const page = await browser.newPage();
  await page.setOfflineMode(true);
  await page.setContent(readFileSync(0, "utf8"));
  const cdp = await page.createCDPSession();
  const { product } = await cdp.send("Browser.getVersion");
  await page.$eval("input", (input) => (input.value = "100"));
  await page.click("button");
  const rows = await page.$$eval("tr:not([hidden])", (rows) =>
    rows.map((r) => r.cells[0].textContent),
  );
  if (JSON.stringify(rows) !== '["Orbit Mini"]')
    throw Error("Incorrect catalog result");
  console.log(JSON.stringify({ product, rows }));
} finally {
  await browser.close();
}
