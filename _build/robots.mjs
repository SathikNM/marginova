// The 10 robots. withRobot puts one beside the words at the top of a page: next to the text on a computer, small at the right of the heading on a phone.
// stand: the robot stands on the box below. above: it keeps clear of a list below.
// The pictures are assets/img/robots, made by _build/robot/web-robots.py. The number is the width; every picture is 520 high.
const wide = { analyst: 588, auditor: 457, 'budget-planner': 545, 'cash-keeper': 559, cfo: 414, graduate: 522, 'growth-hero': 535, 'model-builder': 546, support: 554, teacher: 600 };
export const robot = (name, later) => { if (!wide[name]) throw new Error('No robot called ' + name); return `<figure class="bot"><img src="assets/img/robots/${name}.webp" alt="" width="${wide[name]}" height="520"${later ? ' loading="lazy"' : ''} decoding="async"></figure>`; };
export const withRobot = (name, words, { stand, above, later } = {}) => `<div class="withbot${stand ? ' stand' : ''}${above ? ' above' : ''}">${robot(name, later)}<div>${words}</div></div>`;
