/* Veille IT Maroc : visuels générés (étoile khatam + pictogramme du sujet) */
(function () {
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeUrl = u => /^https?:\/\//i.test(u) ? u : '#';
const MAIN = {maroc:'#0f5b44', cyber:'#d0110a', ia:'#2e6f8e', cloud:'#1c2b33', biz:'#e8a317', tech:'#5a6066'};
const G = {
 lock:'<path d="M0-30 26-20V2C26 18 14 28 0 34-14 28-26 18-26 2V-20Z"/><path class="k" d="M-9-2h18v14H-9zM-5-2v-6a5 5 0 0 1 10 0v6"/>',
 patch:'<path d="M0-30 26-20V2C26 18 14 28 0 34-14 28-26 18-26 2V-20Z"/><path class="k" d="M-11 2l8 8 15-17" stroke-width="6"/>',
 bug:'<ellipse cx="0" cy="4" rx="16" ry="22"/><circle cx="0" cy="-22" r="9"/><path class="o" d="M-16-6h-14M16-6h14M-16 8h-14M16 8h14M-14 22l-10 10M14 22l10 10"/><path class="k" d="M0-14v40"/>',
 hook:'<path class="o" d="M8-32v40a14 14 0 1 1-28 0v-8" stroke-width="7"/><path d="M-26 0-20-12-14 0z"/>',
 key:'<circle cx="-12" cy="-6" r="16"/><circle class="h" cx="-12" cy="-6" r="6"/><path class="o" d="M2 4 28 30M18 20l8-8M24 26l6-6" stroke-width="7"/>',
 db:'<ellipse cx="0" cy="-20" rx="24" ry="9"/><path d="M-24-20v40c0 5 11 9 24 9s24-4 24-9v-40"/><path class="k" d="M-24-6c0 5 11 9 24 9s24-4 24-9M-24 8c0 5 11 9 24 9s24-4 24-9"/>',
 skull:'<path d="M-22-4a22 24 0 1 1 44 0v10l-6 4v10h-32V10l-6-4z"/><circle class="h" cx="-9" cy="-2" r="6"/><circle class="h" cx="9" cy="-2" r="6"/><path class="k" d="M-6 20v-6M0 20v-6M6 20v-6"/>',
 eye:'<path d="M-32 0C-20-18 20-18 32 0 20 18-20 18-32 0z"/><circle class="h" cx="0" cy="0" r="10"/><circle cx="0" cy="0" r="4"/>',
 nodes:'<circle cx="0" cy="0" r="9"/><circle cx="-24" cy="-18" r="6"/><circle cx="24" cy="-18" r="6"/><circle cx="-24" cy="18" r="6"/><circle cx="24" cy="18" r="6"/><path class="o" d="M-20-15-6-4M20-15 6-4M-20 15-6 4M20 15 6 4"/>',
 chat:'<path d="M-30-24h60v38H-6l-14 14v-14h-10z"/><path class="k" d="M-16-6h0M0-6h0M16-6h0" stroke-width="7"/>',
 robot:'<rect x="-22" y="-18" width="44" height="36" rx="8"/><circle class="h" cx="-9" cy="-2" r="5"/><circle class="h" cx="9" cy="-2" r="5"/><path class="o" d="M0-18v-10M-30-4v10M30-4v10"/><circle cx="0" cy="-30" r="4"/>',
 cloud:'<path d="M-22 14a12 12 0 0 1 0-24 16 16 0 0 1 30-6 12 12 0 0 1 14 18 8 8 0 0 1-4 12z"/>',
 chip:'<rect x="-18" y="-18" width="36" height="36" rx="4"/><rect class="h" x="-8" y="-8" width="16" height="16"/><path class="o" d="M-10-18v-10M0-18v-10M10-18v-10M-10 18v10M0 18v10M10 18v10M-18-10h-10M-18 0h-10M-18 10h-10M18-10h10M18 0h10M18 10h10"/>',
 server:'<rect x="-24" y="-28" width="48" height="16" rx="3"/><rect x="-24" y="-8" width="48" height="16" rx="3"/><rect x="-24" y="12" width="48" height="16" rx="3"/><path class="k" d="M12-20h0M12 0h0M12 20h0" stroke-width="6"/>',
 chart:'<path d="M-22 26V8h10v18zM-5 26V-4h10v30zM12 26V-18h10v44z"/><path class="o" d="M-28 30H28M-24-6 0-22 10-14 26-30"/>',
 coin:'<circle cx="0" cy="0" r="26"/><path class="k" d="M8-12a10 8 0 1 0 0 12 10 8 0 1 1 0 12M0-20v40" transform="translate(-4 -6) scale(.9)"/>',
 deal:'<path d="M-32-4l14-12 12 6 8-6 12 4 18 10-14 16-10-4-8 8-10-4-6 6-16-14z"/><path class="k" d="M-6-10l14 12M2 14l-8-8M10 10l-8-8"/>',
 scale:'<path class="o" d="M0-28v54M-18 26h36M-26-18h52"/><path d="M-26-18-36 6h20zM26-18 16 6h20z"/><circle cx="0" cy="-28" r="5"/>',
 gov:'<path d="M-30-10 0-28 30-10z"/><path d="M-24-6h8v26h-8zM-4-6h8v26h-8zM16-6h8v26h-8z"/><rect x="-30" y="22" width="60" height="6"/>',
 rocket:'<path d="M0-32c14 10 16 30 10 44H-10C-16-2-14-22 0-32z"/><circle class="h" cx="0" cy="-10" r="5"/><path d="M-10 4-20 18h10zM10 4l10 14H10z"/><path class="o" d="M-4 20l-2 10M4 20l2 10"/>',
 cap:'<path d="M-34-6 0-22 34-6 0 10z"/><path d="M-20 2v14c8 8 32 8 40 0V2L0 12z"/><path class="o" d="M30-4v20"/>',
 arch:'<path d="M-24 30V-4a24 24 0 0 1 48 0v34z"/><path class="h" d="M-14 30V-2a14 14 0 0 1 28 0v32z"/><path class="o" d="M-30 30h60"/>',
 phone:'<rect x="-16" y="-28" width="32" height="56" rx="5"/><path class="k" d="M-5 20H5"/>',
 laptop:'<rect x="-22" y="-22" width="44" height="30" rx="3"/><path d="M-32 12h64l-6 10h-52z"/>'
};
const RULE = {
 maroc: [['cap',/forme|formation|ecole|universit|talent/], ['server',/data center|datacenter|centre de donnees/], ['gov',/ministere|dgssi|cndp|gouvern|loi|decret|ministres/], ['lock',/cyber|securite|ia/]], dmaroc: 'arch',
 cyber: [['skull',/rancon|ransom/], ['eye',/espion|spy|surveill|backdoor|porte derobee/], ['hook',/phish|hamecon|fraud|arnaque|scam/], ['key',/password|mot de passe|2fa|authenti|identifiant|credential/], ['db',/fuite|breach|donnees|data|leak|compromis/], ['patch',/correctif|patch|corrige|mise a jour/], ['bug',/faille|vuln|cve|flaw|bug|exploit|zero-day/]], dcyber: 'lock',
 ia: [['robot',/agent|robot|autonom/], ['chat',/chat|gpt|claude|gemini|assistant|copilot/], ['chip',/puce|gpu|nvidia/]], dia: 'nodes',
 cloud: [['chip',/processeur|gpu|puce|chip|epyc|nvidia|quantique|tsmc/], ['server',/datacenter|data center|serveur|server|reseau|stockage/]], dcloud: 'cloud',
 biz: [['deal',/rachat|acquiert|acqui|rachete|fusion|deal/], ['scale',/justice|procureur|amende|loi|regulat|enquete|sec |audition|senat|proces/], ['rocket',/startup|start-up|leve|raise|valorisation|valuation/], ['coin',/milliard|billion|md\$|chiffre d'affaires|revenu|investi/]], dbiz: 'chart',
 tech: [['laptop',/pc|laptop|windows|mac|logiciel|software|navigateur|chrome|appli|app /]], dtech: 'phone'
};
const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const glyph = i => { const t = norm(i.t + ' ' + (i.to || '') + ' ' + (i.r || '')); const r = RULE[i.c] || RULE.tech; const m = r.find(([, re]) => re.test(t)); return m ? m[0] : (RULE['d' + i.c] || 'phone'); };
const hsh = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
const star = (x, y, r) => { const a = r * .7071; return `<rect x="${x-a}" y="${y-a}" width="${2*a}" height="${2*a}"/><rect x="${x-a}" y="${y-a}" width="${2*a}" height="${2*a}" transform="rotate(45 ${x} ${y})"/>`; };
/* Carte éditoriale sobre : aplat de la rubrique, étoile khatam au trait, rubrique + source en typographie */
const PRO = {maroc:['#0f5b44','#e8a317'], cyber:['#10191e','#ff5a4e'], ia:['#1f4e66','#7fb6d1'], cloud:['#1c2b33','#7fb6d1'], biz:['#2b2f33','#e8a317'], tech:['#3c4449','#f5f1ea']};
const CATL = {maroc:'Maroc', cyber:'Cybersécurité', ia:'IA et données', cloud:'Cloud et infrastructure', biz:'Business et marché', tech:'Produits et tech'};
const art = (i, W = 400, H = 200) => {
  const h = hsh(i.u), [bg, ac] = PRO[i.c] || PRO.tech;
  const R = 120 + h % 40, cx = W - 30 - (h >> 4) % 40, cy = H * .5 + ((h >> 9) % 40) - 20, a = R * .7071, r2 = R * .62, a2 = r2 * .7071;
  const src = String(i.s || ''), fs = src.length > 18 ? 26 : src.length > 12 ? 30 : 36;
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMinYMid slice" aria-hidden="true"><rect width="${W}" height="${H}" fill="${bg}"/>
  <g fill="none" stroke="#fff" stroke-opacity=".10" stroke-width="1.5"><rect x="${cx-a}" y="${cy-a}" width="${2*a}" height="${2*a}"/><rect x="${cx-a}" y="${cy-a}" width="${2*a}" height="${2*a}" transform="rotate(45 ${cx} ${cy})"/><rect x="${cx-a2}" y="${cy-a2}" width="${2*a2}" height="${2*a2}"/><rect x="${cx-a2}" y="${cy-a2}" width="${2*a2}" height="${2*a2}" transform="rotate(45 ${cx} ${cy})"/><circle cx="${cx}" cy="${cy}" r="${R*.25}"/></g>
  <rect x="24" y="26" width="28" height="3" fill="${ac}"/>
  <text x="24" y="50" fill="#fff" fill-opacity=".78" font-family="'IBM Plex Mono',ui-monospace,monospace" font-size="12" font-weight="500" letter-spacing="1.4">${esc((i.cl || CATL[i.c] || '').toUpperCase())}</text>
  <text x="22" y="${H - 28}" fill="#fff" font-family="'Source Serif 4',Georgia,serif" font-size="${fs}" font-weight="600">${esc(src)}</text></svg>`;
};
window.VIM = { esc, safeUrl, art, hsh };
/* static pages: <span class="vis" data-art='{"u":..,"c":..,"t":..}'> */
const fill = () => document.querySelectorAll('[data-art]').forEach(el => { try { el.insertAdjacentHTML('afterbegin', art(JSON.parse(el.dataset.art))); el.removeAttribute('data-art'); } catch (e) {} });
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fill); else fill();
/* menu : faire apparaître l'entrée de la page courante quand le menu défile (mobile) */
const navCur = () => document.querySelectorAll('.links a[aria-current]').forEach(a => { const l = a.parentNode; if (l.scrollWidth > l.clientWidth) l.scrollLeft = a.offsetLeft - l.offsetLeft - 12; });
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', navCur); else navCur();
})();
