// The pictures for week 16 of 2026. tools/photos.js explains the kit.
module.exports = {
  // Miguel surfaces with his substitute, Wilson (23). Ben is left on the ice
  sub: k => ({ tilt: -2, flash: [760, 380], stamp: "28 12 '26", stampLeft: 1,
    back: k.sea() + k.sub(790, 640) + k.player(23, '#1f3a6e', '#2f4f8a', 775, 178, .95) + k.man('miguel', 'win', 540, 196, 1.12) + k.subFront(790, 640, 'SUB') + k.man('ben', 'sad', 60, 330, 1.02) + k.floe(210, 700, 210),
    marks: k.ring(918, 474, 108, 88) }),
  // outside the tuck shop: Phil with his Tucker (44), Nelms with the other one (1)
  tucker: k => ({ bw: 1, tilt: 2, flash: [600, 420], stamp: "27 12 '26", stampLeft: 1,
    back: k.door('Tuck shop') + k.player(44, '#b3202c', '#8a8580', 330, 330, 1.1) + k.man('phil', 'win', 30, 290, 1.2) + k.player(1, '#1b1b1f', '#c9ccd1', 880, 290, 1.1) + k.man('nelms', 'sad', 600, 300, 1.2), marks: k.ring(1045, 640, 104, 100) }),
  // George at the same table as last week, with nobody opposite
  paradise: k => ({ tilt: -1.5, flash: [420, 400], stamp: "24 12 '26", stampLeft: 1,
    back: k.restaurant() + k.p('M720 330 h230 v380 h-230 z', '#8a5a34') + k.p('M752 366 h166 v150 h-166 z', '#a8703a') + k.man('george', 'sad', 200, 200, 1.4) + k.r(-60, 690, 1320, 160, '#f4efe2') + k.glass(560, 650, 1.4) + k.glass(700, 650, 1.4) + k.r(764, 636, 200, 76, '#fff') + k.tx('MILTON', 864, 687, 33), front: k.heads(), marks: k.window() + k.ring(836, 440, 150, 128) }),
  // Phil at the pick and mix with Richardson (5)
  picks: k => ({ tilt: 2, flash: [600, 420], stamp: "26 12 '26", stampLeft: 1,
    back: k.sweets('PICK & MIX') + k.player(5, '#1d4f9c', '#e8eaee', 640, 215, 1.45) + k.man('phil', '', 170, 230, 1.5), marks: k.arrow(1130, 170, 975, 290) }),
};
