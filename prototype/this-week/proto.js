// PROTOTYPE: the design switcher, the reel in B and the bout picker in C. State lives in the page.
{
const V = Object.keys(NAMES), bar = document.querySelector('.protobar'), M = [...document.querySelectorAll('.variant')];
let v = (new URLSearchParams(location.search).get('variant') || location.hash.slice(1)[0] || 'A').toUpperCase(); if (!V.includes(v)) v = 'A';
const show = (k, push) => { v = k; M.forEach(m => m.hidden = m.dataset.v !== k); bar.querySelector('span').innerHTML = `<b>${k}</b> ${NAMES[k]}`; if (push) { try { history.replaceState(null, '', '#' + k.toLowerCase()); } catch (e) {} scrollTo(0, 0); } if (k === 'B') mark(); };
const step = d => show(V[(V.indexOf(v) + d + V.length) % V.length], true);
const [bp, bn] = bar.querySelectorAll('button'); bp.onclick = () => step(-1); bn.onclick = () => step(1);
addEventListener('keydown', e => { if (e.target.closest('input,textarea,[contenteditable],.reel')) return; if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); });
addEventListener('hashchange', () => { const k = location.hash.slice(1).toUpperCase(); if (V.includes(k)) show(k); });
// B
const reel = document.querySelector('.reel'), shots = [...reel.children], at = () => Math.round(reel.scrollLeft / Math.max(1, reel.clientWidth)), chap = [...document.querySelectorAll('.ch button')];
const go = i => reel.scrollTo({ left: Math.max(0, Math.min(shots.length - 1, i)) * reel.clientWidth, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
let seen = -1; function mark() { const i = at(); if (i === seen) return; seen = i; shots.forEach((s, j) => s.classList.toggle('on', j === i)); document.querySelector('.prog i').style.width = (i + 1) / shots.length * 100 + '%'; const c = chap.filter(b => +b.dataset.to <= i).pop(); chap.forEach(b => b.setAttribute('aria-pressed', b === c)); }
reel.addEventListener('scroll', mark, { passive: true }); document.querySelector('.pv').onclick = () => go(at() - 1); document.querySelector('.nx').onclick = () => go(at() + 1); chap.forEach(b => b.onclick = () => go(+b.dataset.to));
reel.addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); go(at() + (e.key === 'ArrowLeft' ? -1 : 1)); } });
// C
const pick = [...document.querySelectorAll('.pick button')]; pick.forEach(b => b.onclick = () => { pick.forEach(x => { x.setAttribute('aria-pressed', x === b); document.getElementById(x.dataset.b).hidden = x !== b; }); });
show(v);
}
