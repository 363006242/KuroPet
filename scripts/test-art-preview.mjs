import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { join } from 'node:path';
import { chromium } from 'playwright-core';

const origin = 'http://127.0.0.1:1439';
const output = process.env.KUROPET_RENDER_OUTPUT;
const capture = process.env.KUROPET_CAPTURE_MOTION === '1';
const vite = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '1439'], { stdio: 'inherit' });
let browser;
try {
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch(origin)).ok) break; } catch { /* local server is starting */ }
    if (i === 59) throw new Error('Could not start Vite');
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  browser = await chromium.launch({
    executablePath: process.env.KUROPET_CHROME,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width: 420, height: 440 } });
  let pageError;
  page.on('pageerror', (error) => { pageError ??= error; });
  await page.route(origin + '/pet-art-test', (route) => route.fulfill({
    contentType: 'text/html',
    body: '<style>body{margin:0;background:#eee8df}main,canvas{width:420px;height:440px;display:block}</style><main></main>',
  }));
  await page.goto(origin + '/pet-art-test');
  const catalog = await page.evaluate(async () => (await import('/src/pets/dogProfile.ts')).BUILTIN_DOGS.map((dog) => dog.id));
  assert.deepEqual(catalog, ['toy-poodle', 'westie']);
  if (output) await mkdir(output, { recursive: true });
  for (const mode of ['3d', '2d']) {
    for (const id of [...catalog, 'black']) {
      const ready = await page.evaluate(async ({ id, mode }) => {
        const cfg = await import('/src/catSkins.ts');
        const skin = cfg.DEFAULT_BUILTIN_CATS.find((pet) => pet.id === id);
        globalThis.pet?.stop();
        globalThis.pet?.dispose?.();
        const canvas = document.createElement('canvas');
        document.querySelector('main').replaceChildren(canvas);
        let pet;
        if (mode === '2d') {
          const { KuroCatEngine } = await import('/src/catEngine.ts');
          pet = new KuroCatEngine(canvas, { embedded: true });
          pet.setCatAppearance(id, skin);
        } else {
          const { KuroCatEngine3D } = await import('/src/catEngine3d.ts');
          pet = new KuroCatEngine3D(canvas, { embedded: true });
          pet.setCatSkin(skin);
        }
        pet.setTailKeyConfig('off', []);
        globalThis.pet = pet;
        pet.start();
        return mode === '3d' && id !== 'black' ? await pet.dog.ready : true;
      }, { id, mode });
      assert.ok(ready, `${id} ${mode} model loaded`);
      await page.waitForFunction(() => pet.elapsed > 0.3 && (!pet.dogCanvas || pet.dogCanvas.isReady()));
      if (mode === '3d') {
        assert.equal(await page.evaluate(() => pet.arms.every((arm) => arm.paw.visible)), id === 'black');
      }
      const png = await page.locator('canvas').screenshot({ path: output && join(output, `${id}-${mode}.png`) });
      assert.ok(png.length > 6500, `${id} ${mode} drew desktop pixels`);
      await page.evaluate(() => pet.onKeyDown(65,false));
      assert.ok(await page.evaluate((mode) => mode === '3d' ? pet.paws.L.down || pet.paws.R.down : pet.heldKeys.has(65),mode));
      await page.evaluate(() => pet.onKeyUp(65));
      if (id !== 'black') {
        await page.evaluate(() => pet.triggerDogAction('tilt'));
        await page.waitForFunction(() => Math.abs(pet.dogPerformance.pose.tilt) > .12);
        if (mode === '3d') {
          assert.equal(await page.evaluate(() => pet.dog.joints.size), 8);
          await page.waitForFunction(() => {
            const joint = pet.dog.joints.get('Head');
            return joint.bone.quaternion.angleTo(joint.rest) > .1;
          });
        }
        await page.evaluate(() => pet.triggerDogAction('wag'));
        await page.waitForFunction(() => Math.abs(pet.dogPerformance.pose.wag) > .24);
        await page.evaluate(() => pet.triggerDogAction('tongue'));
        await page.waitForFunction(() => pet.dogPerformance.pose.tongue > .35);
        if (mode === '3d') {
          await page.waitForFunction(() => pet.dog.tongue?.visible === true);
          await page.evaluate(() => pet.setFpsCap(30));
          assert.ok(await page.evaluate(() => pet.dog.groom.every((part) => !part.visible)));
          await page.evaluate(() => pet.setFpsCap(60));
          assert.ok(await page.evaluate(() => pet.dog.groom.every((part) => part.visible)));
          await page.evaluate(() => pet.setFpsCap(0));
          if (capture && output) {
            const folder = join(output, `${id}-motion`);
            await mkdir(folder, { recursive: true });
            for (let frame = 0; frame < 45; frame++) {
              if (frame === 0 || frame === 12 || frame === 27 || frame === 39) {
                const action = frame === 12 ? 'tilt' : frame === 27 ? 'wag' : 'celebrate';
                if (frame > 0) await page.evaluate((value) => pet.triggerDogAction(value), action);
              }
              if (frame < 12) {
                const key = [65, 75, 83, 74][Math.floor(frame / 3)];
                if (frame % 3 === 0) await page.evaluate((vk) => pet.onKeyDown(vk, false), key);
                if (frame % 3 === 2) await page.evaluate((vk) => pet.onKeyUp(vk), key);
              }
              await page.locator('canvas').screenshot({ path: join(folder, `${String(frame).padStart(3, '0')}.png`) });
            }
          }
        }
      }
      assert.ifError(pageError);
      console.log(`PASS ${mode} ${id}: asset, rendered pixels, keyboard event, legacy paw visibility`);
    }
  }
} finally {
  await browser?.close();
  vite.kill();
}
