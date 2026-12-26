// PROTOTYPE: draws the four semi-finalists with their gloves up. node prototype/this-week/fighters.js
const { chromium } = require('playwright'), { draw } = require('../../tools/cast.js'), O = __dirname + '/img/';
const RED = '#e0202c', BLUE = '#1f5fd6', F = { nelms: RED, phil: BLUE, miguel: RED, ben: BLUE };
(async () => { const b = await chromium.launch(), q = await b.newPage({ viewport: { width: 480, height: 600 }, deviceScaleFactor: 1.5 });
  for (const [k, c] of Object.entries(F)) { await q.setContent(`<body style="margin:0"><svg viewBox="-10 -46 320 400" width="480" height="600"><filter id="wob" filterUnits="userSpaceOnUse" x="-200" y="-200" width="800" height="900"><feTurbulence type="fractalNoise" baseFrequency=".016" numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#wob)" transform="translate(3 3)">${draw(k, '', c)}</g></svg>`); await q.screenshot({ path: O + k + '.png', omitBackground: true }); }
  await b.close(); })();
