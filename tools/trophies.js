// The trophies in the hall, one of each for every manager, in his colours. node tools/trophies.js outdir
// To add an award: draw it here in a 300 x 360 box, standing on y = 350, then add it to AWARDS in tools/trophies.py
const { p, c, g, clip, text, INK } = require('./cast.js'), { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const n = { s: 0 }, S = '#dfe5ec', M = '#b3bdca', D = '#8793a4', Y = '#ffc928', O = '#d99a12', mir = s => s + g(s, 'translate(300 0) scale(-1 1)');
const COL = { phil: ['#ffd23f', '#1f5fd6'], nelms: ['#e8472e', '#ffc36b'], ben: ['#ff8a1f', '#26242b'], tommy: ['#26242b', '#e9edf2'], rosen: ['#1f5fd6', '#ffffff'], fiely: ['#19a7e0', '#d81e2a'], okeefe: ['#4a2fb0', '#e3b23a'], aaron: ['#16305e', '#e8641b'], miguel: ['#0b8a4b', '#d81e2a'], george: ['#2747d1', '#d81e2a'], tpower: ['#8c4fc4', '#ffc928'], abdulla: ['#16a08c', '#ffffff'], rob: ['#b3121d', '#ffffff'], sheet: ['#2f8a4c', '#ffffff'], ghost: ['#6a55a0', '#e9e2ff'] };
const ribbon = (a, b) => p('M86 20 H140 L176 178 H132 z', a) + p('M214 20 H160 L124 178 H168 z', a) + p('M104 20 H122 L158 178 H146 z M196 20 H178 L142 178 H154 z', b, { s: 3 });
const tx1 = () => p('M130 246 L156 226 H168 V300 H184 V318 H128 V300 H146 V256 L134 262 z', '#fff6dc', { s: 5 });
const stand = (w, y, f, hi) => p(`M${150 - w / 2} ${y} H${150 + w / 2} L${150 + w / 2 + 8} 350 H${150 - w / 2 - 8} z`, f) + p(`M${150 - w / 2 + 12} ${y + 12} H${150 + w / 2 - 40}`, 'none', { s: 5, c: hi });
const A = {
  // a tall silver urn under a gold crown, with a gold lion on each handle, on a green stone base
  cup: ([a, b]) => {
    const S = '#ffcf33', M = '#e0a01a', D = '#a8700c';
    const body = 'M84 118 C80 196 100 240 136 254 H164 C200 240 220 196 216 118 z';
    const handle = p('M88 132 C40 112 26 150 44 178 C58 202 88 196 104 226', 'none', { s: 25 }) + p('M88 132 C40 112 26 150 44 178 C58 202 88 196 104 226', 'none', { s: 13, c: S });
    const lion = c(47, 128, 21, O) + c(47, 128, 13, Y, { s: 4 }) + c(42, 125, 2, INK, n) + c(52, 125, 2, INK, n) + p('M44 130 h6 l-3 4 z', INK, { s: 2 }) + p('M34 108 l3 -15 l6 8 l5 -11 l5 11 l6 -8 l2 15 z', Y, { s: 4 });
    const rib = p('M60 176 C34 214 60 250 34 300 L54 294 L62 308 C82 256 58 226 76 186 z', a, { s: 5 }) + p('M72 184 C74 222 98 250 86 306 L100 296 L112 304 C122 254 94 222 90 186 z', b, { s: 5 }) + c(74, 182, 13, a, { s: 5 });
    return mir(handle) + p('M126 250 H174 L180 292 H120 z', M) + p('M112 288 H188 V304 H112 z', S) + p(body, S) + clip(body, p('M176 100 C190 190 170 230 156 260 H230 V100 z', M, n) + p('M80 166 H220 V178 H80 z', D, { s: 0 }) + p('M104 120 C102 172 108 206 124 226', 'none', { s: 12, c: '#fff3c0' })) + p(body)
      + p('M78 106 H222 V124 H78 z', S) + p('M96 106 C100 82 122 76 150 76 C178 76 200 82 204 106 z', S) + p('M116 96 C122 88 134 86 142 86', 'none', { s: 6, c: '#fff3c0' })
      + p('M106 76 L98 24 L122 48 L134 14 L150 42 L166 14 L178 48 L202 24 L194 76 z', Y) + p('M106 62 H194 V78 H106 z', O) + [122, 150, 178].map(x => c(x, 70, 4, '#d81e2a', { s: 2.5 })).join('') + [[98, 22], [134, 12], [166, 12], [202, 22]].map(([x, y]) => c(x, y, 6, Y, { s: 4 })).join('')
      + mir(lion + rib) + p('M94 300 H206 L212 350 H88 z', '#12734a') + p('M98 318 H203', 'none', { s: 5, c: '#e3e8ee' }) + p('M108 330 q12 8 22 0 t24 4', 'none', { s: 4, c: '#3fae7c' });
  },
  // the Rob Rampton Memorial Trophy, for the highest-scoring season ever: a little grander than the championship cup, but not much.
  // Rob in gold, far too tall as usual, with a bottle in one hand and a diamond in the other, in front of a plain disc
  season: ([a, b]) => {
    const ray = Array.from({ length: 10 }, (_, i) => g(p('M-9 -92 H9 L0 -122 z', Y, { s: 4 }), `translate(150 134) rotate(${i * 36 + 18})`)).join('');
    const limb = d => p(d, 'none', { s: 29 }) + p(d, 'none', { s: 18, c: Y }), gem = (x, y, r, f) => c(x, y, r, f, { s: 4 }) + c(x - r * .3, y - r * .3, r * .28, '#fff', n);
    const D = 'M-74 -20 L-46 -52 H46 L74 -20 L0 54 z', spark = (x, y, k) => g(p('M0 -20 L5 -5 L20 0 L5 5 L0 20 L-5 5 L-20 0 L-5 -5 z', '#fff', { s: 3 }), `translate(${x} ${y}) scale(${k})`);
    return ray + c(150, 134, 90, a) + c(150, 134, 90, 'none', { s: 13 }) + c(150, 134, 90, 'none', { s: 6, c: '#fff' })
      // the statue
      + limb('M126 172 Q92 160 104 108') + limb('M174 172 Q214 186 218 146')
      + g(p('M-8 24 V-14 Q-8 -24 -4 -28 V-46 H4 V-28 Q8 -24 8 -14 V24 z', '#2fae62', { s: 4 }) + p('M-8 -4 H8 V12 H-8 z', '#fff', { s: 2.5 }), 'translate(220 132) rotate(12)')
      + p('M122 158 Q150 148 178 158 L184 268 H116 z', Y) + clip('M122 158 Q150 148 178 158 L184 268 H116 z', p('M160 140 L168 280 H200 V140 z', O, n)) + p('M136 156 L150 200 L164 156 z', '#fff3c0', { s: 4 }) + p('M150 166 l6 8 l-3 22 l-3 6 l-3 -6 l-3 -22 z', '#e0202c', { s: 2.5 }) + p('M150 204 V268', 'none', { s: 4 })
      + p('M128 118 C128 98 138 92 150 92 C162 92 172 98 172 118 C172 142 164 154 150 154 C136 154 128 142 128 118 z', Y) + p('M126 114 C124 92 136 84 152 86 C170 84 178 96 173 114 C168 104 160 102 150 102 C140 102 132 104 126 114 z', O, { s: 4 }) + p('M131 118 h16 v12 h-16 z M153 118 h16 v12 h-16 z M147 122 h6', '#fff', { s: 4 }) + p('M142 142 q8 6 16 0', 'none', { s: 4 })
      // the diamond, held over his head
      + g(p(D, '#8be9ff') + clip(D, p('M-74 -20 L-46 -52 L-24 -20 z M24 -20 L46 -52 L74 -20 z', '#c9f7ff', n) + p('M-24 -20 L0 -52 L24 -20 z', '#fff', n) + p('M-74 -20 H-24 L0 54 z', '#5cc9f5', n) + p('M24 -20 H74 L0 54 z', '#f3a6ff', n)) + p('M-74 -20 H74 M-46 -52 L-24 -20 L0 -52 L24 -20 L46 -52 M-24 -20 L0 54 L24 -20', 'none', { s: 3.5 }) + p(D, 'none'), 'translate(110 74) rotate(-9) scale(.62)')
      // a stepped plinth in the holder's colours, set with jewels
      + p('M92 262 H208 V284 H92 z', Y) + p('M102 269 h64', 'none', { s: 4, c: '#fff3c0' }) + p('M72 284 H228 V320 H72 z', b === '#ffffff' ? a : b) + p('M50 320 H250 V350 H50 z', Y) + p('M62 329 h110', 'none', { s: 5, c: '#fff3c0' }) + gem(150, 302, 11, '#8be9ff')
      + spark(168, 40, .7);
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
  // the most playoff wins: a victory bell on a frame, as college football teams ring when they win. It must not look like the Lombardi Trophy
  playoffs: ([a, b]) => {
    const t = b === '#ffffff' ? '#fff' : b, B = 'M150 92 C112 92 104 128 100 168 C96 206 84 224 66 240 V256 H234 V240 C216 224 204 206 200 168 C196 128 188 92 150 92 z', L = '#e2a24a', K = '#b06f22';
    return mir(p('M44 62 H70 L62 322 H20 z', a) + p('M50 80 L38 306', 'none', { s: 6, c: t })) + p('M28 34 H272 V66 H28 z', a) + p('M42 50 H258', 'none', { s: 6, c: t }) + mir(c(28, 50, 15, Y, { s: 6 }))
      + p('M136 62 H164 V96 H136 z', D) + c(150, 268, 19, D) + p('M150 236 V262', 'none', { s: 12 })
      + p(B, L) + clip(B, p('M168 80 C176 150 182 210 200 262 H250 V80 z', K, n) + p('M128 114 C118 140 118 176 106 212', 'none', { s: 12, c: '#ffe2a6' })) + p(B) + p('M101 160 H199 M95 194 H205', 'none', { s: 5 }) + p('M60 238 H240 V258 H60 z', L) + p('M74 247 h70', 'none', { s: 5, c: '#ffe2a6' })
      + p('M8 318 H292 V350 H8 z', '#7a4526') + p('M22 329 h120', 'none', { s: 5, c: '#b57846' });
  },
  // the belt: beat the man who has it and it is yours
  belt: ([a, b]) => p('M96 262 H204 L214 350 H86 z', '#5a3018') + p('M104 276 H170', 'none', { s: 5, c: '#a5663a' }) + p('M8 150 C40 112 260 112 292 150 L286 238 C250 208 50 208 14 238 z', a) + p('M20 160 C60 130 240 130 280 160 M24 220 C60 196 240 196 276 220', 'none', { s: 4, c: b, x: ' stroke-dasharray="9 9"' }) + mir(p('M30 158 L72 146 V204 L34 216 z', Y) + c(52, 180, 11, '#e0202c', { s: 4 }))
    + p('M150 78 L176 96 L212 100 L216 140 L236 176 L212 212 L200 244 L150 262 L100 244 L88 212 L64 176 L84 140 L88 100 L124 96 z', Y) + c(150, 172, 62, O) + c(150, 172, 48, a, { s: 5 }) + g(p('M-38 0 Q0 -42 38 0 Q0 42 -38 0 z', '#a5552a', { s: 5 }) + p('M-13 -6 H13 M-8 -12 v11 M0 -12 v11 M8 -12 v11', 'none', { s: 3.5, c: '#fff' }), 'translate(150 172) rotate(-20)') + p('M122 104 L116 76 L136 90 L150 66 L164 90 L184 76 L178 104 z', Y, { s: 5 }) + mir(c(94, 124, 6, '#fff', { s: 3 })) + mir(c(98, 226, 6, '#fff', { s: 3 })),
  // the highest score in one week, called "Giving him the business" after the referee who announced it and acted out the punches:
  // that referee in gold, throwing a big punch, with his microphone and his flag, on a scoreboard that can go no higher
  score: ([a, b]) => {
    const body = 'M112 128 Q146 112 182 128 L188 252 H108 z', limb = (d, f = Y) => p(d, 'none', { s: 35 }) + p(d, 'none', { s: 23, c: f });
    return p('M232 34 L262 12 M252 60 L290 50 M196 22 L202 -8', 'none', { s: 9, c: '#ffe58a' })
      + g(p('M0 0 C-10 -26 14 -38 34 -28 C50 -20 40 4 54 14 C34 28 12 22 0 0 z', '#ffe02e') + c(4, 2, 8, '#e0202c', { s: 4 }), 'translate(14 34) rotate(-14)')
      + limb('M122 146 Q82 176 100 206', '#fff') + p('M84 170 l20 10 M84 190 l22 0', 'none', { s: 7 })
      + p(body, '#fff') + clip(body, [112, 138, 164, 190].map(x => p(`M${x - 6} 110 V260`, 'none', { s: 12 })).join('')) + p(body) + p('M104 240 H190 V258 H104 z', '#26242b', { s: 5 }) + p('M138 240 h20 v18 h-20 z', Y, { s: 4 })
      + limb('M176 146 Q222 146 220 92', '#fff') + p('M206 128 l28 12 M208 108 l26 4', 'none', { s: 7 })
      // his fist
      + p('M184 66 C178 36 192 28 206 32 C212 20 228 22 232 32 C246 26 258 36 256 52 L252 82 Q248 98 230 98 H206 Q190 96 184 66 z', Y) + p('M206 34 L208 56 M232 34 L232 56', 'none', { s: 5 }) + p('M186 66 Q200 54 218 62 Q228 70 218 78 Q206 82 200 78', Y, { s: 6 })
      // his head, cap and microphone
      + p('M116 84 C116 60 176 60 176 84 C176 112 164 126 146 126 C128 126 116 112 116 84 z', Y) + p('M110 78 C108 40 180 36 182 74 L182 80 Q146 68 110 80 z', '#fff') + p('M110 80 Q86 80 84 90 Q100 96 122 88 z', '#26242b') + p('M130 50 L126 74 M162 48 L166 74', 'none', { s: 5 })
      + p('M126 92 l12 4 M166 92 l-12 4', 'none', { s: 6 }) + c(134, 101, 3.5, INK, n) + c(158, 101, 3.5, INK, n) + c(146, 114, 7, '#7a1420', { s: 4 })
      + g(p('M-6 4 H6 L4 40 H-4 z', '#26242b', { s: 4 }) + c(0, -4, 12, '#b3bdca', { s: 5 }), 'translate(108 172) rotate(14)') + c(104, 208, 15, Y)
      // the plinth: 999, in lights
      + p('M70 256 H230 V334 H70 z', a) + p('M86 268 H214 V322 H86 z', '#17131f', { s: 5 }) + [116, 144, 172].map(x => p(`M${x + 14} 291 H${x} V278 H${x + 14} V312 H${x}`, 'none', { s: 7, c: '#ffe02e' })).join('') + [98, 200].map(x => c(x, 282, 4, '#ff5a4d', n) + c(x, 308, 4, '#ff5a4d', n)).join('') + p('M54 332 H246 V352 H54 z', b === '#ffffff' ? Y : b);
  },
  // the longest run of wins: a flame that has not gone out
  streak: ([a, b]) => p('M150 256 C70 256 48 190 84 134 C92 158 104 164 112 158 C100 104 132 66 172 26 C166 74 204 92 214 140 C222 132 224 122 222 112 C262 176 242 256 150 256 z', '#ff7a1a') + p('M150 256 C104 252 96 208 122 176 C130 188 138 188 142 180 C140 148 156 130 172 114 C172 150 200 168 198 206 C196 238 178 254 150 256 z', '#ffd23f', { s: 5 }) + p('M150 254 C130 248 130 222 150 202 C170 222 170 248 150 254 z', '#fff6dc', n) + p('M74 244 H226 L200 292 H100 z', Y) + p('M92 258 H180', 'none', { s: 6, c: '#fff3c0' }) + stand(108, 290, a, b),
  // the Calvin Johnson Award for Almost Winning: a silver hand at full stretch, and a ball just out of reach. The board marks the last yard
  almost: ([a, b]) => {
    const t = b === '#ffffff' ? '#fff' : b, H = 'M116 214 C108 190 104 178 92 164 C82 150 98 138 110 150 L124 166 L116 106 C114 90 134 88 137 104 L144 146 L147 92 C148 76 168 76 168 92 L167 146 L180 102 C184 88 202 94 199 108 L188 156 L206 130 C215 118 231 129 223 142 C208 168 196 190 186 214 z';
    return g(p('M-46 0 Q0 -54 46 0 Q0 54 -46 0 z', '#a5552a') + p('M-31 -13 Q-25 0 -31 13 M31 -13 Q25 0 31 13', 'none', { s: 5, c: '#fff' }) + p('M-14 -7 H14 M-9 -13 v12 M0 -13 v12 M9 -13 v12', 'none', { s: 3.5, c: '#fff' }), 'translate(166 22) rotate(-18)')
      + p('M88 20 L104 28 M92 52 L106 48 M244 22 L228 26 M236 54 L222 46', 'none', { s: 6 })
      + p(H, S) + clip(H, p('M172 80 C176 150 176 190 168 220 H240 V80 z', M, n) + p('M126 104 L134 158 M157 92 L156 150', 'none', { s: 5, c: '#fff' })) + p(H) + p('M124 188 Q148 172 174 184', 'none', { s: 5 })
      + p('M108 210 H194 L202 300 H100 z', a) + p('M104 246 H198 L200 268 H102 z', t, { s: 5 }) + p('M102 204 H200 V222 H102 z', a, { s: 6 })
      + p('M60 298 H240 V350 H60 z', '#2f9a55') + p('M84 300 V348 M120 316 V332 M150 316 V332 M180 316 V332', 'none', { s: 6, c: '#fff' }) + p('M216 300 V348', 'none', { s: 9, c: Y });
  },
  // Prevented George, after the Medal of Honor: a pale blue ribbon with white stars, an eagle on a bar, and a star standing on one point in a green wreath, with George in the middle
  'keep-out': ([a, b]) => {
    const pt = (r, i) => `${(150 + r * Math.sin(i * Math.PI / 5)).toFixed(1)} ${(248 + r * Math.cos(i * Math.PI / 5)).toFixed(1)}`, star = (x, y, r) => p('M' + Array.from({ length: 10 }, (_, i) => `${(x + (i % 2 ? r * .42 : r) * Math.sin(i * Math.PI / 5)).toFixed(1)} ${(y - (i % 2 ? r * .42 : r) * Math.cos(i * Math.PI / 5)).toFixed(1)}`).join(' L') + ' z', '#fff', n);
    const blue = '#7fc1ea', S5 = 'M' + Array.from({ length: 10 }, (_, i) => pt(i % 2 ? 56 : 106, i)).join(' L') + ' z';
    return mir(p('M40 -10 H84 L132 34 V66 H112 z', blue)) + p('M112 14 H188 L204 34 V66 L188 84 H112 L96 66 V34 z', blue) + [[128, 34], [172, 34], [150, 50], [128, 66], [172, 66]].map(q => star(...q, 11)).join('')
      // the eagle on its bar
      + mir(p('M142 104 C120 82 88 84 66 98 C78 100 82 104 84 110 C94 108 98 112 100 118 C112 116 124 122 142 126 z', Y, { s: 5 })) + p('M136 96 C136 84 164 84 164 96 L160 132 H140 z', Y, { s: 5 }) + c(151, 90, 10, Y, { s: 5 }) + p('M158 86 l11 6 l-11 4 z', O, { s: 3 }) + p('M88 126 H212 V146 H88 z', Y, { s: 6 })
      + mir(c(108, 154, 9, 'none', { s: 13 }) + c(108, 154, 9, 'none', { s: 5, c: Y }))
      + c(150, 248, 76, 'none', { s: 29 }) + c(150, 248, 76, 'none', { s: 17, c: '#2f9a55' }) + Array.from({ length: 20 }, (_, i) => g(p('M0 -85 L6 -76 L0 -67', 'none', { s: 3.5, c: '#1c6b39' }), `translate(150 248) rotate(${i * 18})`)).join('')
      + p(S5, Y) + [0, 2, 4, 6, 8].map(i => c(...pt(100, i).split(' ').map(Number), 9, Y, { s: 5 })).join('') + c(150, 248, 44, a, { s: 6 })
      // George: cap, goggles and moustache
      + p('M124 246 H176 C178 274 166 286 150 286 C134 286 122 274 124 246 z', '#f6cba6', { s: 4.5 }) + p('M122 244 C120 212 180 212 178 244 z', '#2a50c8', { s: 4.5 }) + p('M118 244 Q150 234 182 244 Q150 256 118 244 z', '#d8303a', { s: 4 }) + mir(c(139, 230, 8, '#a9dcf0', { s: 4 })) + mir(c(140, 260, 3, INK, n)) + p('M144 267 H156 V274 H144 z', '#5b3a22', n);
  },
  // the biggest win of a season: a medal with a jagged edge and a fist
  rough: ([a, b]) => p('M86 20 H140 L176 178 H132 z', a) + p('M214 20 H160 L124 178 H168 z', a) + p('M104 20 H122 L158 178 H146 z M196 20 H178 L142 178 H154 z', b, { s: 3 }) + c(150, 172, 13, S, { s: 6 }) + p('M150 166 L169 192 L198 179 L201 211 L233 214 L220 243 L246 262 L220 281 L233 310 L201 313 L198 345 L169 332 L150 358 L131 332 L102 345 L99 313 L67 310 L80 281 L54 262 L80 243 L67 214 L99 211 L102 179 L131 192 z', '#e0202c') + c(150, 262, 58, '#fff6dc', { s: 5 }) + p('M112 262 V236 Q112 226 122 226 Q131 226 131 234 Q131 222 141 222 Q151 222 151 232 Q151 222 161 222 Q171 222 171 234 Q171 228 180 228 Q190 228 190 240 V274 Q190 296 172 302 H132 Q112 294 112 262 z', '#ffd9b0', { s: 6 }) + p('M131 234 V254 M151 232 V254 M171 234 V254', 'none', { s: 5 }) + p('M112 262 Q112 254 122 254 H152 Q164 254 164 265 Q164 276 152 276 H138', '#ffd9b0', { s: 5 }),
  // reached the final: a silver medal with a cup on it
  silver: ([a, b]) => ribbon(a, b) + c(150, 182, 15, S, { s: 6 }) + c(150, 268, 80, S) + c(150, 268, 60, M, { s: 5 }) + p('M124 232 H176 V252 C176 274 166 282 156 285 V296 H170 V308 H130 V296 H144 V285 C134 282 124 274 124 252 z M124 240 C106 236 106 264 127 264 M176 240 C194 236 194 264 173 264', '#fff', { s: 5 }) + p('M96 236 C104 218 118 208 134 202', 'none', { s: 8, c: '#fff' }),
  // made the playoffs: a bronze medal with a football on it
  bronze: ([a, b]) => ribbon(a, b) + c(150, 182, 15, '#d98a4e', { s: 6 }) + c(150, 268, 80, '#d98a4e') + c(150, 268, 60, '#a85c2a', { s: 5 }) + g(p('M-44 0 Q0 -52 44 0 Q0 52 -44 0 z', '#f3c39a', { s: 5 }) + p('M-17 0 H17 M-10 -8 V8 M0 -8 V8 M10 -8 V8', 'none', { s: 4.5 }), 'translate(150 268) rotate(-24)') + p('M96 236 C104 218 118 208 134 202', 'none', { s: 8, c: '#ffd9b8' }),
  // the most points in a season: only a medal
  points: ([a, b]) => p('M86 20 H140 L176 178 H132 z', a) + p('M214 20 H160 L124 178 H168 z', a) + p('M104 20 H122 L158 178 H146 z M196 20 H178 L142 178 H154 z', b, { s: 3 }) + c(150, 182, 15, Y, { s: 6 }) + c(150, 268, 80, Y) + c(150, 268, 60, O, { s: 5 }) + tx1() + p('M96 236 C104 218 118 208 134 202', 'none', { s: 8, c: '#fff3c0' }),
};
module.exports = { A, COL };
if (require.main === module) (async () => { const [, , out, only] = process.argv, b = await chromium.launch(), Q = Object.keys(A).filter(k => !only || only.split(',').includes(k)).flatMap(k => Object.keys(COL).map(i => [k, i]));
  const ps = await Promise.all([0, 1, 2, 3].map(() => b.newPage({ viewport: { width: 330, height: 400 }, deviceScaleFactor: 4 / 3 })));
  await Promise.all(ps.map(async (q, j) => { for (const [k, i] of Q.filter((_, x) => x % 4 === j)) { await q.setContent(`<style>body{margin:0}</style><svg width="330" height="400" viewBox="-15 -26 330 400" style="display:block"><filter id="wob" filterUnits="userSpaceOnUse" x="-60" y="-80" width="440" height="500"><feTurbulence type="fractalNoise" baseFrequency=".016" numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#wob)" transform="translate(3 3)">${A[k](COL[i])}</g></svg>`); await q.screenshot({ path: path.join(out, `${k}-${i}.png`), omitBackground: true }); } })); await b.close(); })();
