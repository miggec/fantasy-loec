// The pictures for week 15 of 2026. tools/photos.js explains the kit.
module.exports = {
  // O'Keefe smuggles Sanders (23) through town. Phil, who threw him out, watches from a window
  sanders: k => ({ tilt: -3, flash: [560, 470], stamp: "18 12 '26", stampLeft: 1,
    back: k.street() + k.r(884, 70, 300, 330, '#ffd97a') + k.clip('M884 70 h300 v330 h-300 z', k.man('phil', 'win', 890, 86, .95)) + k.r(870, 392, 328, 26, '#9aa0b0') + k.hidden(23, '#5a3a1e', '#7a7f6a', 500, 226, 1.56) + k.man('okeefe', 'sad', 110, 170, 1.75) + k.tag('$20', 962, 610, 12, 1.05),
    marks: k.ring(964, 612, 116, 104) + k.arrow(760, 90, 900, 170) }),
  // Tommy on the bench with Addison (3)
  addison: k => ({ bw: 1, tilt: 2.5, flash: [600, 420], stamp: "20 12 '26",
    back: k.field() + k.benchBack(120, 560, 960) + k.player(3, '#4f2a80', '#4f2a80', 640, 226, 1.4) + k.man('tommy', 'sad', 200, 200, 1.5) + k.benchSeat(120, 752, 960), front: k.leaves(), marks: k.ring(856, 650, 128, 112) }),
  // Fiely shows Allen (3) the door
  allen: k => ({ tilt: -2, flash: [600, 430], stamp: "17 12 '26", stampLeft: 1,
    back: k.door('Way out') + k.player(3, '#1c6fb8', '#e8eaee', 640, 280, 1.4) + k.man('fiely', '', 170, 220, 1.55) + k.box(850, 720, 1.25, 'Allen'), marks: k.arrow(1130, 330, 1010, 440) }),
  // George dines with Milton (14)
  milton: k => ({ bw: 1, tilt: 1.5, flash: [560, 400],
    back: k.restaurant() + k.player(14, '#0c5a50', '#0c5a50', 640, 190, 1.4) + k.man('george', 'win', 190, 190, 1.45) + k.r(-60, 690, 1320, 160, '#f4efe2') + k.glass(560, 650, 1.4) + k.glass(690, 650, 1.4), front: k.heads(), marks: k.window() }),
};
