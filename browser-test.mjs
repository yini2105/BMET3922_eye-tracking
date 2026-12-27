import {chromium} from '/Users/sunny/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']});
try{
const page=await browser.newPage({viewport:{width:1300,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('http://127.0.0.1:8765');await page.click('#demo');
await page.waitForFunction(()=>document.querySelector('#stateText').textContent.includes('Pupil candidate'));
await page.click('#calibrate');await page.waitForFunction(()=>document.querySelector('#stateText').textContent==='Inside tolerance circle');
assert.ok(Number(await page.locator('#distance').textContent())<1);
await page.selectOption('#motion','large');await page.waitForFunction(()=>document.querySelector('#stateText').textContent.startsWith('ALARM:'));
await page.screenshot({path:'tmp/pupil-prototype-circle-ui.png',fullPage:true});
for(const mode of ['vertical','diagonal']){await page.selectOption('#motion',mode);await page.waitForFunction(()=>document.querySelector('#stateText').textContent.startsWith('ALARM:'));}
await page.selectOption('#motion','blink');await page.waitForFunction(()=>document.querySelector('#stateText').textContent==='Tracking unavailable');
assert.equal(await page.locator('#distance').textContent(),'—');
await page.selectOption('#motion','still');await page.waitForFunction(()=>document.querySelector('#stateText').textContent==='Inside tolerance circle');
assert.equal(await page.locator('#tolerance').inputValue(),'1');
await page.click('#sound');assert.equal(await page.locator('#sound').textContent(),'Mute alarm sound');
await page.click('#testSound');await page.click('#sound');assert.equal(await page.locator('#sound').textContent(),'Enable alarm sound');
await page.locator('#tolerance').fill('0.2');await page.locator('#tolerance').dispatchEvent('input');
await page.selectOption('#motion','small');await page.waitForFunction(()=>document.querySelector('#stateText').textContent.startsWith('ALARM:'));
await page.locator('#tolerance').fill('1');await page.locator('#tolerance').dispatchEvent('input');
await page.waitForFunction(()=>document.querySelector('#stateText').textContent==='Inside tolerance circle');
const dl=page.waitForEvent('download');await page.click('#export');assert.equal((await dl).suggestedFilename(),'pupil-session.csv');
await page.click('#stop');assert.equal(await page.locator('#stateText').textContent(),'Camera stopped');
await page.click('#start');await page.waitForFunction(()=>document.querySelector('#stateText').textContent==='Select one eye');
assert.ok((await page.locator('#scaleStatus').textContent()).includes('has not been supplied'));
assert.equal(await page.locator('#toleranceVal').textContent(),'20 px');
await page.locator('summary').click();await page.fill('#cameraScale','25');await page.click('#applyScale');
assert.equal(await page.locator('#toleranceVal').textContent(),'1.00 mm');
assert.ok((await page.locator('#scaleStatus').textContent()).startsWith('25.00'));
await page.click('#stop');assert.equal(await page.locator('#toleranceVal').textContent(),'20 px');
await page.setViewportSize({width:390,height:844});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth));
assert.deepEqual(errors,[]);console.log('Browser checks passed: synthetic detection, calibration, warning, loss, recovery, CSV export, stop and mobile layout.');
}finally{await browser.close();}
