let points = require('./rotated-points.json');

console.log(`

M ${points[0][0]} ${points[0][1]}
C ${points[1][0]} ${points[1][1]}
${points[2][0]} ${points[2][1]}
${points[3][0]} ${points[3][1]}
C ${points[4][0]} ${points[4][1]}
${points[5][0]} ${points[5][1]}
${points[6][0]} ${points[6][1]}
C ${points[7][0]} ${points[7][1]}
${points[8][0]} ${points[8][1]}
${points[9][0]} ${points[9][1]}
C${points[10][0]} ${points[10][1]}
${points[11][0]} ${points[11][1]}
${points[12][0]} ${points[12][1]}
C${points[13][0]} ${points[13][1]}
${points[14][0]} ${points[14][1]}
${points[15][0]} ${points[15][1]}
L ${points[16][0]} ${points[16][1]}
C ${points[17][0]} ${points[17][1]}
${points[18][0]} ${points[18][1]}
${points[19][0]} ${points[19][1]}
L${points[20][0]} ${points[20][1]}
Z

`);