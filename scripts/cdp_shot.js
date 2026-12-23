#!/usr/bin/env node
/**
 * 通过 Chrome DevTools Protocol 对本地预览 URL 截图（真实等待，保证地图瓦片/GL 渲染完成）。
 *
 * 前置：先启动无头 Chrome（端口不与 Adobe UXP 占用的 9223 冲突，建议 9337）：
 *   "/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new \
 *     --remote-debugging-port=9337 --remote-allow-origins=* --no-sandbox \
 *     --enable-unsafe-swiftshader --hide-scrollbars --window-size=1400,900 \
 *     --user-data-dir="<temp profile>" about:blank
 * Windows 上用 Bash 工具时路径写 /c/Program Files/Google/Chrome/Application/chrome.exe。
 *
 * 用法：
 *   node cdp_shot.js --url "http://127.0.0.1:60332/static-html/<hash>/map.html" \
 *                    --out map.png --width 1400 --height 900 --wait 16000 --port 9337
 * 兼容位置参数： node cdp_shot.js <url> <out> [waitMs] [port]
 */
const fs = require('fs');

function parseArgs(argv) {
  const a = { port: 9337, width: 1400, height: 900, wait: 16000 };
  if (argv[0] && !argv[0].startsWith('--')) {
    a.url = argv[0]; a.out = argv[1];
    if (argv[2]) a.wait = parseInt(argv[2], 10);
    if (argv[3]) a.port = parseInt(argv[3], 10);
    return a;
  }
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i].replace(/^--/, '');
    const v = argv[i + 1];
    if (k === 'port' || k === 'width' || k === 'height' || k === 'wait') a[k] = parseInt(v, 10);
    else a[k] = v;
    i++;
  }
  return a;
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  if (!a.url || !a.out) { console.error('need --url and --out'); process.exit(1); }

  const list = await (await fetch(`http://127.0.0.1:${a.port}/json/list`)).json();
  const target = list.find(t => t.type === 'page');
  if (!target) throw new Error('no page target on port ' + a.port);
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let id = 0;
  const pending = new Map();
  const issues = [];
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === 'Network.loadingFailed') issues.push('NET: ' + m.params.errorText + ' | ' + (m.params.type || ''));
    if (m.method === 'Runtime.exceptionThrown') issues.push('JS: ' + (m.params.exceptionDetails.text || ''));
  };
  const send = (method, params = {}) => new Promise(resolve => {
    const i = ++id; pending.set(i, resolve);
    ws.send(JSON.stringify({ id: i, method, params }));
  });

  await send('Page.enable');
  await send('Network.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width: a.width, height: a.height, deviceScaleFactor: 1, mobile: false
  });
  await send('Page.navigate', { url: a.url });
  await new Promise(r => setTimeout(r, a.wait));
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  if (!shot.result || !shot.result.data) {
    console.log('capture error', JSON.stringify(shot).slice(0, 400)); process.exit(1);
  }
  fs.writeFileSync(a.out, Buffer.from(shot.result.data, 'base64'));
  console.log('saved', a.out, fs.statSync(a.out).size, 'bytes', `${a.width}x${a.height}`);
  if (issues.length) console.log('issues (通常可忽略):\n  ' + issues.slice(0, 12).join('\n  '));
  ws.close();
}
main().catch(e => { console.error(e); process.exit(1); });
