// The trophies in the hall, one of each for every manager, in his colours. node tools/trophies.js outdir
// To add an award: draw it here in a 300 x 360 box, standing on y = 350, then add it to AWARDS in tools/trophies.py
const { p, c, g, clip, text, INK } = require('./cast.js'), { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const n = { s: 0 }, S = '#dfe5ec', M = '#b3bdca', D = '#8793a4', Y = '#ffc928', O = '#d99a12', mir = s => s + g(s, 'translate(300 0) scale(-1 1)');
const COL = { phil: ['#ffd23f', '#1f5fd6'], nelms: ['#e8472e', '#ffc36b'], ben: ['#ff8a1f', '#26242b'], tommy: ['#26242b', '#e9edf2'], rosen: ['#1f5fd6', '#ffffff'], fiely: ['#19a7e0', '#d81e2a'], okeefe: ['#e8641b', '#5a3420'], aaron: ['#16305e', '#e8641b'], miguel: ['#0b8a4b', '#d81e2a'], george: ['#2747d1', '#d81e2a'], tpower: ['#8c4fc4', '#ffc928'], abdulla: ['#16a08c', '#ffffff'], rob: ['#b3121d', '#ffffff'], sheet: ['#2f8a4c', '#ffffff'], ghost: ['#6a55a0', '#e9e2ff'] };
const stand = (w, y, f, hi) => p(`M${150 - w / 2} ${y} H${150 + w / 2} L${150 + w / 2 + 8} 350 H${150 - w / 2 - 8} z`, f) + p(`M${150 - w / 2 + 12} ${y + 12} H${150 + w / 2 - 40}`, 'none', { s: 5, c: hi });
const A = {
  // a tall silver urn under a gold crown, with a gold lion on each handle, on a green stone base
  cup: ([a, b]) => {
    const body = 'M84 118 C80 196 100 240 136 254 H164 C200 240 220 196 216 118 z';
    const handle = p('M88 132 C40 112 26 150 44 178 C58 202 88 196 104 226', 'none', { s: 25 }) + p('M88 132 C40 112 26 150 44 178 C58 202 88 196 104 226', 'none', { s: 13, c: S });
    const lion = c(47, 128, 21, O) + c(47, 128, 13, Y, { s: 4 }) + c(42, 125, 2, INK, n) + c(52, 125, 2, INK, n) + p('M44 130 h6 l-3 4 z', INK, { s: 2 }) + p('M34 108 l3 -15 l6 8 l5 -11 l5 11 l6 -8 l2 15 z', Y, { s: 4 });
    const rib = p('M60 176 C34 214 60 250 34 300 L54 294 L62 308 C82 256 58 226 76 186 z', a, { s: 5 }) + p('M72 184 C74 222 98 250 86 306 L100 296 L112 304 C122 254 94 222 90 186 z', b, { s: 5 }) + c(74, 182, 13, a, { s: 5 });
    return mir(handle) + p('M126 250 H174 L180 292 H120 z', M) + p('M112 288 H188 V304 H112 z', S) + p(body, S) + clip(body, p('M176 100 C190 190 170 230 156 260 H230 V100 z', M, n) + p('M80 166 H220 V178 H80 z', D, { s: 0 }) + p('M104 120 C102 172 108 206 124 226', 'none', { s: 12, c: '#fff' })) + p(body)
      + p('M78 106 H222 V124 H78 z', S) + p('M96 106 C100 82 122 76 150 76 C178 76 200 82 204 106 z', S) + p('M116 96 C122 88 134 86 142 86', 'none', { s: 6, c: '#fff' })
      + p('M106 76 L98 24 L122 48 L134 14 L150 42 L166 14 L178 48 L202 24 L194 76 z', Y) + p('M106 62 H194 V78 H106 z', O) + [122, 150, 178].map(x => c(x, 70, 4, '#d81e2a', { s: 2.5 })).join('') + [[98, 22], [134, 12], [166, 12], [202, 22]].map(([x, y]) => c(x, y, 6, Y, { s: 4 })).join('')
      + mir(lion + rib) + p('M94 300 H206 L212 350 H88 z', '#12734a') + p('M98 318 H203', 'none', { s: 5, c: '#e3e8ee' }) + p('M108 330 q12 8 22 0 t24 4', 'none', { s: 4, c: '#3fae7c' });
  },
  // a gold and porcelain toilet with a crown, on a wooden plinth
  toilet: ([a, b]) => p('M100 60 H200 V152 H100 z', '#fff') + p('M172 62 H198 V150 H172 z', '#d8e6ea', n) + p('M100 60 H200 V152 H100 z') + p('M90 44 H210 V66 H90 z', '#eef6f8') + p('M114 84 h24', 'none', { s: 16 }) + p('M114 84 h24', 'none', { s: 7, c: Y })
    + p('M72 160 H228 C232 214 204 236 188 242 L194 292 H106 L112 242 C96 236 68 214 72 160 z', '#fff') + clip('M72 160 H228 C232 214 204 236 188 242 L194 292 H106 L112 242 C96 236 68 214 72 160 z', p('M190 150 C196 220 160 230 170 300 H240 V150 z', '#d8e6ea', n)) + p('M72 160 H228 C232 214 204 236 188 242 L194 292 H106 L112 242 C96 236 68 214 72 160 z')
    + c(150, 160, 94, a, { ry: 25 }) + c(150, 160, 64, '#7ccdee', { ry: 13 }) + p('M112 158 q14 -7 28 0', 'none', { s: 4, c: '#fff' })
    + p('M112 44 L104 4 L128 22 L150 -4 L172 22 L196 4 L188 44 z', Y) + p('M112 32 H188 V46 H112 z', O) + [128, 150, 172].map(x => c(x, 39, 3.5, b, { s: 2.5 })).join('')
    + p('M96 288 H204 V302 H96 z', Y) + stand(130, 300, '#7a4526', '#b57846'),
  // a silver shield on dark wood, with a ball in the middle and small shields around it
  shield: ([a, b]) => {
    const W = 'M150 14 C184 38 226 46 262 40 C270 160 238 254 150 306 C62 254 30 160 38 40 C74 46 116 38 150 14 z', V = 'M150 44 C178 62 208 68 236 66 C240 160 214 232 150 274 C86 232 60 160 64 66 C92 68 122 62 150 44 z', T = 'M150 84 C168 95 186 99 203 98 C205 158 188 202 150 230 C112 202 95 158 97 98 C114 99 132 95 150 84 z';
    const small = (x, y, r) => g(p('M-10 -10 q10 4 20 0 q2 18 -10 26 q-12 -8 -10 -26 z', Y, { s: 4 }), `translate(${x} ${y}) rotate(${r})`);
    return p('M112 286 H188 L200 336 H100 z', '#5a3018') + p('M84 330 H216 V350 H84 z', '#7a4526') + p(W, '#6d3b1f') + p('M52 66 C52 150 74 220 122 264', 'none', { s: 6, c: '#a5663a' }) + p(V, S) + clip(V, p('M150 40 H250 V290 H150 z', M, n) + p('M78 84 C78 150 92 196 120 230', 'none', { s: 9, c: '#fff' })) + p(V) + p(T, a) + clip(T, p('M90 170 L210 100 V134 L90 204 z', b, { s: 5 })) + p(T)
      + g(p('M-46 0 Q0 -50 46 0 Q0 50 -46 0 z', '#a5552a') + p('M-31 -12 Q-25 0 -31 12 M31 -12 Q25 0 31 12', 'none', { s: 5, c: '#fff' }) + p('M-14 -7 H14 M-9 -13 v12 M0 -13 v12 M9 -13 v12', 'none', { s: 3.5, c: '#fff' }), 'translate(150 150) rotate(-20)')
      + [[80, 104, 0], [84, 152, 0], [102, 200, 0], [220, 104, 0], [216, 152, 0], [198, 200, 0], [150, 68, 0], [150, 246, 0]].map(q => small(...q)).join('');
  },
};
(async () => { const [, , out] = process.argv, b = await chromium.launch(), Q = Object.keys(A).flatMap(k => Object.keys(COL).map(i => [k, i]));
  const ps = await Promise.all([0, 1, 2, 3].map(() => b.newPage({ viewport: { width: 330, height: 400 }, deviceScaleFactor: 4 / 3 })));
  await Promise.all(ps.map(async (q, j) => { for (const [k, i] of Q.filter((_, x) => x % 4 === j)) { await q.setContent(`<style>body{margin:0}</style><svg width="330" height="400" viewBox="-15 -26 330 400" style="display:block"><filter id="wob" filterUnits="userSpaceOnUse" x="-60" y="-80" width="440" height="500"><feTurbulence type="fractalNoise" baseFrequency=".016" numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#wob)" transform="translate(3 3)">${A[k](COL[i])}</g></svg>`); await q.screenshot({ path: path.join(out, `${k}-${i}.png`), omitBackground: true }); } })); await b.close(); })();
