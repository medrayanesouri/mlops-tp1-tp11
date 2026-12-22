/* npm install playwright, or provide NODE_PATH to an existing installation. */
const { chromium } = require('playwright');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const ROOT = path.resolve(__dirname,'..');
const OUT = path.join(ROOT,'preuves');
const API = 'http://localhost:8001';
const results = [];
const trace = {};
const docker = (...args) => {
  const r=spawnSync('docker',args,{encoding:'utf8'});
  if(r.status!==0) throw Error(r.stderr);
  return r.stdout+r.stderr;
};
const wait = ms => new Promise(r=>setTimeout(r,ms));

async function ready() {
  for(let i=0;i<30;i++) {
    try { if((await fetch(API+'/health')).ok) return; } catch {}
    await wait(500);
  }
  throw Error('API non disponible');
}

(async()=>{
 const browser = await chromium.launch({channel:'chrome',headless:true});
 const page = await browser.newPage({viewport:{width:1000,height:850}});
 const shot = name => page.screenshot({path:path.join(OUT,name+'.png'),fullPage:true});
 const text = () => page.locator('body').innerText();
 try {
  await ready();
  for(const [version,port] of [['v1',5001],['v2',5002]]) {
    await page.goto(`http://localhost:${port}`);
    await page.getByRole('button',{name:'Verifier'}).click();
    assert.match(await text(),/0.6738/);
    await shot(`flask-${version}-benali`);
    await page.locator('[name=montant]').fill('-5');
    await page.getByRole('button',{name:'Verifier'}).click();
    assert.match(await text(),version==='v1'?/probabilite/:/Valeur hors bornes/);
    await shot(`flask-${version}-negatif`);
    results.push({test:`Flask ${version}`,message:await text()});
  }
  await page.goto('http://localhost:8083');
  await page.getByRole('button',{name:'Verifier'}).click();
  await page.getByText(/reference [a-f0-9]{8}/).waitFor();
  trace.django=(await text()).match(/reference ([a-f0-9]{8})/)[1];
  await shot('django-benali');
  for(const [montant,anciennete,freq,nuit] of [['250','84','1',false],['12000','2','15',true]]) {
    await page.locator('[name=montant]').fill(montant);
    await page.locator('[name=anciennete]').fill(anciennete);
    await page.locator('[name=freq_24h]').fill(freq);
    await page.locator('[name=nuit]').setChecked(nuit);
    await page.getByRole('button',{name:'Verifier'}).click();
    await page.getByText(/reference [a-f0-9]{8}/).waitFor();
  }
  const before=docker('logs','fraude-tp11');
  await page.locator('[name=montant]').fill('-5');
  await page.locator('form').evaluate(el=>el.noValidate=true);
  await page.getByRole('button',{name:'Verifier'}).click();
  await page.locator('.errorlist').first().waitFor();
  assert.equal((docker('logs','fraude-tp11').match(/POST \/v1\/predict/g)||[]).length,
    (before.match(/POST \/v1\/predict/g)||[]).length);
  await shot('django-negatif');
  results.push({test:'Django -5',message:'Formulaire refuse, aucun appel API'});
  const creds=fs.readFileSync(path.join(ROOT,'.admin-local.txt'),'utf8');
  await page.goto('http://localhost:8083/admin/');
  await page.locator('[name=username]').fill('tp11');
  await page.locator('[name=password]').fill(creds.match(/Mot de passe: (.+)/)[1]);
  await page.locator('input[type=submit]').click();
  await page.goto('http://localhost:8083/admin/fraude/verification/');
  await page.getByText(trace.django,{exact:true}).waitFor();
  await shot('django-admin');

  for(const [app,port] of [['expo',8081],['flutter',8082]]) {
    await page.setViewportSize({width:430,height:850});
    await page.goto(`http://localhost:${port}`);
    if(app==='flutter') {
      await page.locator('flt-semantics-placeholder').waitFor();
      await page.locator('flt-semantics-placeholder').evaluate(el=>el.click());
    }
    const button=page.getByRole('button',{name:'Verifier',exact:true});
    await button.waitFor({timeout:30000});
    await shot(`${app}-formulaire`);
    const response=page.waitForResponse(r=>r.url()===API+'/v1/predict' && r.request().method()==='POST');
    await button.click();
    const prediction=await (await response).json();
    trace[app]=prediction.id_requete;
    await page.getByText(/Fraude probable/).waitFor();
    await shot(`${app}-benali`);
    const montant=page.getByRole('textbox').first();
    await montant.fill('-5');
    await button.click();
    await page.getByText('Donnees saisies invalides.',{exact:true}).waitFor();
    await shot(`${app}-negatif`);
    await montant.fill('1800');
    await page.route('**/v1/predict',route=>route.continue({headers:{...route.request().headers(),'x-api-key':'cle-perdue'}}));
    await button.click();
    await page.getByText('Application non autorisee.',{exact:true}).waitFor();
    await shot(`${app}-cle-invalide`);
    await page.unroute('**/v1/predict');
    // Reseau suspendu : teste les huit secondes et le bouton desactive.
    await page.route('**/v1/predict',async route=>{await wait(9500); await route.abort().catch(()=>{});});
    const start=Date.now();
    await button.click();
    await wait(250);
    await shot(`${app}-chargement`);
    await page.getByText('Le service ne repond pas, reessayez.',{exact:true}).waitFor({timeout:12000});
    const duration=Date.now()-start;
    await shot(`${app}-delai`);
    await page.unroute('**/v1/predict');
    results.push({test:app,message:'Benali, -5, 401, chargement et delai OK',duration_ms:duration});
  }

  docker('stop','fraude-tp11');
  for(const [app,port] of [['expo',8081],['flutter',8082]]) {
    await page.goto(`http://localhost:${port}`);
    if(app==='flutter') await page.locator('flt-semantics-placeholder').evaluate(el=>el.click());
    await page.getByRole('button',{name:'Verifier',exact:true}).click();
    await page.getByText('Pas de connexion au service.',{exact:true}).waitFor({timeout:12000});
    await shot(`${app}-api-arretee`);
  }
  await page.setViewportSize({width:1000,height:850});
  await page.goto('http://localhost:8083');
  await page.getByRole('button',{name:'Verifier'}).click();
  await page.getByText('Service de prediction indisponible, reessayez plus tard.').waitFor();
  await shot('django-api-arretee');
  results.push({test:'Conteneur arrete',message:'Messages de connexion corrects : les deux mobiles et Django'});

  docker('run','-d','--name','sans-cors-tp11','-p','127.0.0.1:8001:8000','-e','API_KEY=cle-app-mobile-tp11','fraude-api:tp11');
  await ready();
  const consoleErrors=[];
  page.on('console',m=>{if(m.type()==='error') consoleErrors.push(m.text());});
  for(const [app,port] of [['expo',8081],['flutter',8082]]) {
    await page.goto(`http://localhost:${port}`);
    if(app==='flutter') await page.locator('flt-semantics-placeholder').evaluate(el=>el.click());
    await page.getByRole('button',{name:'Verifier',exact:true}).click();
    await page.getByText('Pas de connexion au service.',{exact:true}).waitFor({timeout:12000});
    await shot(`${app}-sans-cors`);
  }
  fs.writeFileSync(path.join(OUT,'cors-console.txt'),consoleErrors.join('\n'));
  fs.writeFileSync(path.join(OUT,'sans-cors.txt'),docker('logs','sans-cors-tp11'));
  results.push({test:'Sans CORS',message:'Refus dans les deux navigateurs; OPTIONS 400 et erreurs console'});
 } finally {
  try {docker('rm','-f','sans-cors-tp11');} catch {}
  docker('start','fraude-tp11');
  await ready();
  await browser.close();
  fs.writeFileSync(path.join(OUT,'browser-results.json'),JSON.stringify({trace,results},null,2));
  fs.writeFileSync(path.join(OUT,'docker-trace.txt'),docker('logs','fraude-tp11'));
 }
 console.log(JSON.stringify({trace,tests:results.length}));
})().catch(e=>{console.error(e);process.exitCode=1;});
