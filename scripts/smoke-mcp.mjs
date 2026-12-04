import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const exe = process.argv[2];
assert.ok(exe, 'Pass the full path to the KuroPet executable.');
const data = await mkdtemp(join(tmpdir(), 'kuropet-smoke-'));
const port = 28499;
const url = `http://127.0.0.1:${port}`;
const env = { ...process.env, KUROPET_DATA_DIR: data };
const rpcBody = (method, params) => ({ jsonrpc: '2.0', id: 1, method, params });
const request = (path, data) => fetch(url + path, data === undefined ? {} : {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
});
let child;
try {
  const readSettings = spawnSync(exe, ['--mcp'], {
    encoding: 'utf8', env,
    input: JSON.stringify(rpcBody('tools/call', { name: 'get_settings', arguments: {} })) + '\n',
  });
  assert.equal(readSettings.status, 0, readSettings.stderr);
  const initialSettings = JSON.parse(JSON.parse(readSettings.stdout.trim()).result.content[0].text);
  assert.equal(initialSettings.mcpPort, 28430);
  await writeFile(join(data, 'settings.json'), JSON.stringify({ ...initialSettings, mcpPort: port }));
  child = spawn(exe, [], { env, stdio: 'inherit', windowsHide: false });
  const health = await (async () => {
    for (let i = 0; i < 75; i++) {
      try {
        const response = await request('/health');
        if (response.ok) return response.json();
      } catch { /* Native initialization may take a moment. */ }
      await new Promise((resolve) => setTimeout(resolve, 250));
    }
    throw new Error('No MCP health response from the native app.');
  })();
  assert.equal(health.name, 'kuropet');
  const tools = await (await request('/mcp', rpcBody('tools/list', {}))).json();
  assert.ok(tools.result.tools.some((tool) => tool.name === 'upsert_pet'));

  const call = async (name, args = {}, expectError = false) => {
    const response = await request('/mcp', rpcBody('tools/call', { name, arguments: args }));
    assert.equal(response.status, 200);
    const { result } = await response.json();
    assert.equal(result.isError, expectError, result.content[0].text);
    return expectError ? result.content[0].text : JSON.parse(result.content[0].text);
  };
  const { pets } = await call('list_pets', { species: 'dog' });
  assert.deepEqual(pets.map((pet) => pet.id).sort(), ["toy-poodle", "westie"]);
  assert.equal((await call('list_pets', { species: 'cat' })).pets.length, 6);
  await call('switch_pet', { id: 'toy-poodle' });
  assert.equal((await call('list_pets')).activePetId, 'toy-poodle');
  for (const mode of ['2d', '3d']) {
    await call('update_settings', { renderMode: mode });
    assert.equal((await call('get_settings')).renderMode, mode);
  }
  const pack = JSON.parse(await readFile(new URL('../examples/pet-pack-v1.json', import.meta.url), 'utf8'));
  const customized = await call('upsert_pet', { pet: pack.pet });
  assert.equal(customized.pet.dogBreed, 'toy-poodle');
  assert.deepEqual(customized.pet.dogSculpt.earSize, pack.pet.dogSculpt.earSize);
  assert.equal((await call('list_pets')).activePetId, pack.pet.id);
  await call('upsert_pet', { pet: { ...pack.pet, dogSculpt: { ...pack.pet.dogSculpt, head: [8, 1] } } }, true);
  await call('switch_pet', { id: 'nonexistent' }, true);
  for (const source of ['Codex', 'WorkBuddy', 'Claude', 'Cursor', 'Gemini', 'Antigravity']) {
    const { dispatched, event } = await (await request(`/hook?source=${source}`, {
      status: 'working', text: source + ' smoke test',
    })).json();
    assert.equal(dispatched, true, source);
    assert.equal(event.source, source);
  }
  const additionalIds = Array.from({ length: 4 }, (_, index) => `parallel-dog-${index}`);
  await Promise.all(additionalIds.map((id, index) => {
    const pet = { id, name: `Parallel pet ${index}`, dogBreed: 'toy-poodle' };
    if (index % 2 === 0) return call('upsert_pet', { pet, activate: false });
    return new Promise((resolve, reject) => {
      const stdio = spawn(exe, ['--mcp'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
      let stdout = '';
      let stderr = '';
      stdio.stdout.setEncoding('utf8').on('data', (chunk) => { stdout += chunk; });
      stdio.stderr.setEncoding('utf8').on('data', (chunk) => { stderr += chunk; });
      stdio.on('error', reject);
      stdio.on('close', (code) => {
        try {
          assert.equal(code, 0, stderr);
          const { result } = JSON.parse(stdout.trim());
          assert.equal(result.isError, false, result.content[0].text);
          resolve();
        } catch (error) {
          reject(error);
        }
      });
      stdio.stdin.end(JSON.stringify(rpcBody('tools/call', {
        name: 'upsert_pet', arguments: { pet, activate: false },
      })) + '\n');
    });
  }));
  const afterConcurrent = await call('list_pets', { species: 'dog' });
  for (const id of additionalIds) assert.ok(afterConcurrent.pets.some((pet) => pet.id === id), id);
  const privateContext = await call('update_settings', { privacyPasswordGuard: false }, true);
  assert.match(privateContext, /security/i);
  const disk = JSON.parse(await readFile(join(data, 'cats.json'), 'utf8'));
  assert.equal(disk.find((pet) => pet.id === pack.pet.id).furColor, pack.pet.furColor);
  console.log('PASS native MCP: stdio, HTTP, catalog, switching, render settings, customized dog persistence, concurrent HTTP/stdio writes, input validation, six AI source hooks');
} finally {
  if (child && child.exitCode === null && child.signalCode === null) {
    await new Promise((resolve) => {
      const timer = setTimeout(resolve, 3000);
      child.once('exit', () => { clearTimeout(timer); resolve(); });
      child.kill();
    });
  }
  await rm(data, { recursive: true, force: true });
}
