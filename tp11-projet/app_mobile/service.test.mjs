import { test, afterEach } from 'node:test';
import assert from 'node:assert/strict';
import { predire } from './src/service.js';
const original = globalThis.fetch;
const api = {url:'http://test',cle:'cle'};
afterEach(() => {globalThis.fetch = original;});
test('JSON et en-tete', async () => {
  globalThis.fetch = async (url, options) => {
    assert.equal(options.headers['X-API-Key'],'cle');
    assert.equal(url,'http://test/v1/predict');
    return new Response(JSON.stringify({probabilite:0.6738}),{status:200});
  };
  assert.equal((await predire(api,{})).probabilite,0.6738);
});
for (const [code,message] of [[401,'Application non autorisee.'],[422,'Donnees saisies invalides.'],
  [429,'Trop de demandes, patientez une minute.'],[500,'Erreur du service (500).']]) {
  test(`HTTP ${code}`,async () => {
    globalThis.fetch = async () => new Response('{}',{status:code});
    await assert.rejects(predire(api,{}),{message});
  });
}
test('reseau indisponible',async () => {
  globalThis.fetch=async()=>{throw new TypeError('offline');};
  await assert.rejects(predire(api,{}),{message:'Pas de connexion au service.'});
});
test('delai maximum',async () => {
  globalThis.fetch=(_, {signal})=>new Promise((resolve,reject)=>signal.addEventListener('abort',()=>reject(new DOMException('timeout','AbortError'))));
  await assert.rejects(predire(api,{},20),{message:'Le service ne repond pas, reessayez.'});
});
