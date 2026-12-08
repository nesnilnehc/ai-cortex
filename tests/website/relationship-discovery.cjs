const assert = require('node:assert/strict');
const { before, after, test } = require('node:test');
const { chromium } = require('playwright');

const skills = ['orchestrate-ui-design', 'assess-ui-experience'];
const base = 'http://127.0.0.1:4174';
let browser;

before(async () => { browser = await chromium.launch(); });
after(async () => { await browser?.close(); });

for (const [width, height] of [[1280, 720], [390, 844]]) {
  test(`Relationship topic reveals UI skills at ${width} × ${height}`, async () => {
    const mobile = width < 768;
    const page = await browser.newPage({ viewport: { width, height }, isMobile: mobile, hasTouch: mobile });
    try {
      await page.goto(`${base}/zh.html?lang=zh&view=relations#capabilities`);
      const topic = page.locator('[data-context="design"]');
      const title = topic.getByRole('button', { name: /^把事情说清楚/ });
      await title.waitFor();
      assert.equal(await title.getAttribute('aria-expanded'), 'false');
      assert.match(await topic.locator('.topic-purpose').innerText(), /界面设计/);

      if (mobile) await title.tap();
      else await title.press('Enter');
      assert.equal(await title.getAttribute('aria-expanded'), 'true');
      assert.equal(await page.locator('#detail-panel').isVisible(), false);
      const entries = skills.map(id => topic.locator(`[data-skill="${id}"]`));
      for (const entry of entries) assert.equal(await entry.isVisible(), true);
      assert.match(await entries[1].innerText(), /按条件调用/);

      if (mobile) {
        for (const entry of entries) {
          const box = await entry.boundingBox();
          assert.ok(box.x >= 0 && box.x + box.width <= width && box.y >= 0 && box.y + box.height <= height,
            'both UI skills are visible after the topic expands');
        }
        const finalEntry = topic.locator('[data-skill="review-technical-design"]');
        await finalEntry.scrollIntoViewIfNeeded();
        assert.equal(await topic.locator('.local-skill-scroll').evaluate(el => el.scrollTop), 0);
        const last = await finalEntry.boundingBox();
        assert.ok(last.y >= 0 && last.y + last.height <= height, 'page scroll reaches the final skill');
      } else {
        const list = await topic.locator('.local-skill-scroll').boundingBox();
        for (const entry of entries) {
          const box = await entry.boundingBox();
          assert.ok(box.y >= list.y && box.y + box.height <= Math.min(height, list.y + list.height) + 1,
            'both UI skills fit in the expanded desktop list without scrolling');
        }
      }

      if (mobile) await title.tap();
      else await title.press('Space');
      assert.equal(await title.getAttribute('aria-expanded'), 'false');
      assert.equal(await title.evaluate(el => el === document.activeElement), true);
      const explanation = topic.getByRole('button', { name: /^主题说明/ });
      await explanation.click();
      assert.equal(await title.getAttribute('aria-expanded'), 'false');
      assert.equal(await page.locator('#detail-title').innerText(), '把事情说清楚');
      await page.locator('#close-panel').click();
      assert.equal(await explanation.evaluate(el => el === document.activeElement), true);
      await page.getByRole('button', { name: '分类' }).click();
      const category = page.locator('#map-quality');
      await category.getByText('设计与验证', { exact: true }).click();
      assert.equal(await category.evaluate(el => el.open), true);
      assert.equal(await page.locator('#detail-panel').isVisible(), false);
    } finally {
      await page.close();
    }
  });

  test(`Skill search reveals each UI skill at ${width} × ${height}`, async () => {
    const mobile = width < 768;
    const page = await browser.newPage({ viewport: { width, height }, isMobile: mobile, hasTouch: mobile });
    try {
      await page.goto(`${base}/zh.html?lang=zh&view=relations#capabilities`);
      const find = page.getByRole('link', { name: '查找技能' });
      for (const id of skills) {
        if (mobile) await find.tap();
        else await find.press('Enter');
        const input = page.getByRole('searchbox');
        assert.equal(await input.evaluate(el => el === document.activeElement), true);
        await input.fill('界面');
        for (const skill of skills) assert.equal(await page.locator(`[data-tool="${skill}"]`).isVisible(), true);
        await input.fill(id);
        await page.locator(`[data-tool="${id}"]`).click();
        const selected = page.locator(`[data-skill="${id}"]`);
        assert.equal(await selected.getAttribute('aria-pressed'), 'true');
        assert.match(await page.locator('#detail-title').innerText(), new RegExp(id));
        const node = await selected.boundingBox();
        const panel = await page.locator('#detail-panel').boundingBox();
        assert.ok(node.x >= 0 && node.x + node.width <= width + 1 && node.y >= 0
          && node.y + node.height <= (width < 1200 ? panel.y : height) + 1, 'selected skill remains on screen');
        await page.locator('#close-panel').click();
        assert.equal(await selected.evaluate(el => el === document.activeElement), true);
        if (mobile) {
          const list = page.locator('[data-branch="design"] .local-skill-scroll');
          assert.equal(await list.evaluate(el => el.scrollHeight === el.clientHeight), true,
            'closing details restores ordinary page scrolling');
        }
      }
    } finally {
      await page.close();
    }
  });
}

test('Selected skills stay above Work details on a 360px phone', async () => {
  const width = 360;
  const page = await browser.newPage({ viewport: { width, height: 667 }, isMobile: true, hasTouch: true, colorScheme: 'dark' });
  try {
    await page.goto(`${base}/?lang=en&view=relations#capabilities`);
    for (const id of skills) {
      await page.getByRole('link', { name: 'Find a skill' }).tap();
      await page.getByRole('searchbox').fill(id);
      await page.locator(`[data-tool="${id}"]`).tap();
      await page.locator('#panel-work-button').tap();
      const node = await page.locator(`[data-skill="${id}"]`).boundingBox();
      const panel = await page.locator('#detail-panel').boundingBox();
      const toolbar = await page.locator('.view-switch').boundingBox();
      assert.ok(node.x >= 0 && node.x + node.width <= width
        && node.y >= toolbar.y + toolbar.height && node.y + node.height <= panel.y,
        `${id} remains visible between the toolbar and open Work details`);
      await page.locator('#close-panel').tap();
    }
  } finally {
    await page.close();
  }
});
