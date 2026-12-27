// Draws one frame of a Marginova video on a 1920 x 1080 canvas. Used by render-videos.mjs.
(function () {
  var W = 1920, H = 1080, BLUE = '#2158D9', NIGHT = '#1A47B3', SKY = '#7FA3F5', ICE = '#A9C2FA', PALE = '#E9EFFD', GOLD = '#F0AE1B', INK = '#0E1B3D', SOFT = '#46527A';
  var c, FLOOR = 790;
  var cl = function (x) { return Math.max(0, Math.min(1, x)); };
  var ez = function (x) { x = cl(x); return 1 - Math.pow(1 - x, 3); };
  var fmt = function (n, d) { return (n < 0 ? '\u2212' : '') + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var sg = function (n) { return (n > 0 ? '+' : '') + fmt(n); };
  var rect = function (x, y, w, h, f, a) { c.globalAlpha = a == null ? 1 : a; c.fillStyle = f; c.fillRect(x, y, w, h); c.globalAlpha = 1; };
  var text = function (s, x, y, z, o) { o = o || {}; c.globalAlpha = o.a == null ? 1 : o.a; c.font = (o.w || 600) + ' ' + z + 'px Outfit'; c.textAlign = o.al || 'center'; c.fillStyle = o.f || INK; c.fillText(s, x, y); c.globalAlpha = 1; };
  var line = function (x1, y1, x2, y2, col, w, a, dash) { c.globalAlpha = a == null ? 1 : a; c.strokeStyle = col; c.lineWidth = w || 3; c.setLineDash(dash || []); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); c.setLineDash([]); c.globalAlpha = 1; };
  // the logo: starting bar, costs down, margin up, finishing bar
  var logo = function (x, y, s, p) {
    [[[30, 108, 144, 108, 144, 540, 30, 540], '#12398F'], [[162, 108, 291, 264, 291, 438, 162, 282], '#5B86EA'], [[309, 264, 438, 18, 438, 246, 309, 438], GOLD], [[456, 18, 570, 18, 570, 540, 456, 540], '#12398F']].forEach(function (q, i) {
      var k = ez((p - i * 0.16) / 0.5); c.globalAlpha = k; c.fillStyle = q[1]; c.beginPath();
      for (var j = 0; j < q[0].length; j += 2) c.lineTo(x + q[0][j] * s, y + (q[0][j + 1] + (1 - k) * 90) * s);
      c.fill(); c.globalAlpha = 1;
    });
  };
  var wrap = function (s, z, w, max) { c.font = w + ' ' + z + 'px Outfit'; var out = ['']; s.split(' ').forEach(function (t) { var l = (out[out.length - 1] + ' ' + t).trim(); if (c.measureText(l).width > max && out[out.length - 1]) out.push(t); else out[out.length - 1] = l; }); return out; };
  var card = function (v, t, last) {
    rect(0, 0, W, H, PALE);
    if (last) { logo(660, 150, 1, t / 1.4 + 0.2); text('marginova', 960, 850, 120, { f: '#12398F', a: ez((t - 0.5) / 0.6) }); text('Light up your margins.', 960, 930, 52, { f: SOFT, w: 500, a: ez((t - 0.8) / 0.6) }); return; }
    logo(1240, 250, 1, t / 1.4);
    var L = wrap(v.title, 124, 600, 960); L.forEach(function (s, i) { text(s, 150, 560 - (L.length - 1) * 66 + i * 132, 124, { al: 'left', f: INK, a: ez((t - 0.15) / 0.6) }); });
  };
  var base = function (h, sub) { rect(0, 0, W, H, '#fff'); text(h, 120, 118, 46, { al: 'left' }); if (sub) text(sub, 120, 168, 32, { al: 'left', w: 400, f: SOFT }); };

  var scene = {
    'profit-bridge': function (n, t) {
      base('Operating profit, budget to actual', 'Sample company, one month. The axis starts at 110.');
      var y = function (v) { return FLOOR - 30 - (v - 110) * 7.7; }, bw = 190, X = function (i) { return 140 + i * 290; }, bot = y(110);
      var B = [[110, 145, BLUE, 'Budget', '145', 1, ''], [145, 173, GOLD, 'Volume', '+28', 3, 'Sales'], [163, 173, SKY, 'Discounts', '\u221210', 4, 'Pricing'], [145, 163, SKY, 'Supplier prices', '\u221218', 5, 'Purchasing'], [145, 148, GOLD, 'Overheads', '+3', 6, 'Budget holders'], [110, 148, BLUE, 'Actual', '148', 1, '']];
      B.forEach(function (b, i) {
        if (n < b[5]) return;
        var k = n > b[5] ? 1 : ez((t - (i === 5 ? 0.9 : 0.25)) / 0.8), up = b[2] !== SKY, a = y(b[0]), z = y(b[1]), h = (a - z) * k;
        rect(X(i), up ? a - h : z, bw, h, b[2]);
        text(b[4], X(i) + bw / 2, z - 22, 56, { a: k });
        if (n < 8 || i % 5 === 0) text(b[3], X(i) + bw / 2, bot + 50, 34, { a: k, w: 500 });
        else { var q = n > 8 ? 1 : ez((t - 0.2 - i * 0.25) / 0.5); text(b[3], X(i) + bw / 2, bot + 50, 34, { a: 1, w: 500 }); rect(X(i) - 15, bot - 96, bw + 30, 62, NIGHT, q); text(b[6], X(i) + bw / 2, bot - 53, 30, { a: q, f: '#fff', w: 500 }); }
      });
      [145, 173, 163, 145, 148].forEach(function (v, i) { if (n > i + 2 || (n === i + 2 && i)) line(X(i) + bw, y(v), X(i + 1), y(v), '#8FA0CC', 3, n > i + 2 ? 1 : ez(t / 0.3)); });
      line(110, bot, 1810, bot, '#8FA0CC', 3);
      if (n === 2) { var p = ez(t / 0.7); [0, 1, 2, 3].forEach(function (i) { c.globalAlpha = p; c.setLineDash([14, 10]); c.strokeStyle = SKY; c.lineWidth = 4; c.strokeRect(X(i + 1), y(170 - i * 6), bw, 150); c.setLineDash([]); c.globalAlpha = 1; text('?', X(i + 1) + bw / 2, y(170 - i * 6) + 100, 80, { f: SKY, a: p }); }); }
    },
    'markup-and-margin': function (n, t) {
      if (n === 7) {
        rect(0, 0, W, H, PALE);
        [['Markup', 'profit \u00f7 cost', '20 \u00f7 80 = 25%', 130, SKY], ['Margin', 'profit \u00f7 price', '20 \u00f7 100 = 20%', 990, BLUE]].forEach(function (q, i) {
          var k = ez((t - i * 0.7) / 0.7); c.save(); c.translate(0, (1 - k) * 60); rect(q[3], 170, 800, 560, '#fff', k); rect(q[3], 170, 800, 18, q[4], k);
          text(q[0], q[3] + 60, 310, 92, { al: 'left', a: k }); text(q[1], q[3] + 60, 440, 64, { al: 'left', w: 500, f: SOFT, a: k }); text(q[2], q[3] + 60, 610, 84, { al: 'left', f: BLUE, a: k }); c.restore();
        }); return;
      }
      base('One item that costs 80', '');
      var y = function (v) { return FLOOR - 40 - v * 5.1; }, bar = function (x, cost, prof, kc, kp, name, val) {
        rect(x, y(cost * kc), 330, y(0) - y(cost * kc), BLUE); text('Cost 80', x + 165, y(cost / 2) + 18, 54, { f: '#fff', a: kc });
        if (kp > 0) { rect(x, y(cost + prof * kp), 330, y(cost) - y(cost + prof * kp), GOLD); text(val, x + 165, y(cost + prof / 2) + 18, 50, { a: kp }); text('Price ' + fmt(cost + prof, prof === 20 ? 0 : 2), x + 165, y(cost + prof) - 24, 54, { a: kp }); }
        text(name, x + 165, y(0) + 48, 38, { w: 500, a: kc });
      };
      bar(280, 80, 20, n > 1 ? 1 : ez((t - 0.2) / 0.8), n > 2 ? 1 : n === 2 ? ez((t - 0.4) / 0.8) : 0, n > 1 ? 'Add 25% to cost' : 'The cost', '20');
      if (n >= 4) bar(780, 80, 80 / 3, n > 4 ? 1 : ez((t - 0.2) / 0.8), n > 5 ? 1 : n === 5 ? ez((t - 0.3) / 0.8) : 0, 'Divide by 0.75', '26.67');
      line(200, y(0), 1190, y(0), '#8FA0CC', 3);
      var R = 1250, big = function (a, b, s, k) { text(a, R, 330, 40, { al: 'left', w: 500, f: SOFT, a: k }); text(b, R, 470, 130, { al: 'left', f: BLUE, a: k }); (s || []).forEach(function (q, i) { text(q, R, 550 + i * 52, 40, { al: 'left', w: 400, f: SOFT, a: k }); }); }, k = ez((t - 0.3) / 0.6);
      if (n === 1) big('Margin wanted', '25%', ['of the selling price'], k);
      if (n === 2) big('Cost plus 25%', '100', ['80 \u00d7 1.25'], k);
      if (n === 3) big('Real margin', '20%', ['20 of profit \u00f7 100 of price'], k);
      if (n === 4) big('Cost \u00f7 (1 \u2212 margin)', '80 \u00f7 0.75', ['Cost is the other 75% of the price'], k);
      if (n === 5) big('Real margin', '25%', ['26.67 of profit', '\u00f7 106.67 of price'], k);
      if (n === 6) big('Lost on 10,000 units', fmt(66667 * ez((t - 0.6) / 2)), ['6.67 on every unit, before rounding'], k);
    },
    'profit-without-cash': function (n, t) {
      var S = [100, 120, 140, 160, 180, 200], A = [200, 125, 35, 30, 30, 35, 45], Z = [200, 125, 35, -70, -90, -105, -115], i, k;
      if (n < 4) {
        base('Sales and profit by month', 'Sample company');
        var y = function (v) { return FLOOR - 40 - v * 2.45; };
        for (i = 0; i < 6; i++) {
          k = n > 1 ? 1 : ez((t - 0.2 - i * 0.18) / 0.6); var x = 160 + i * 275, h = S[i] * k;
          rect(x, y(h), 180, y(0) - y(h), n > 1 ? ICE : BLUE);
          if (n === 1) text(fmt(S[i]), x + 90, y(S[i]) - 20, 50, { a: k });
          text('Month ' + (i + 1), x + 90, y(0) + 48, 34, { w: 500 });
          if (n > 1) { var q = n > 2 ? 1 : ez((t - 0.2 - i * 0.12) / 0.5), p = S[i] * 0.25; rect(x, y(S[i]), 180, (y(S[i] - p) - y(S[i])) * q, GOLD); text('+' + fmt(p), x + 90, y(S[i]) - 20, 50, { a: q }); }
          if (n === 3) { q = ez((t - 0.3 - i * 0.1) / 0.5); text('Pay ' + fmt(S[i] * 0.75), x + 90, y(0) - 30, 36, { a: q }); }
        }
        if (n > 1) { rect(1180, 82, 34, 34, GOLD); text('Profit', 1228, 112, 38, { al: 'left', w: 500 }); rect(1390, 82, 34, 34, ICE); text('Costs, paid now', 1438, 112, 38, { al: 'left', w: 500 }); }
        if (n === 3) { k = ez((t - 1.6) / 0.8); var x1 = 250, x2 = 800, yy = y(195); line(x1, yy, x1 + (x2 - x1) * k, yy, NIGHT, 6, k); if (k > 0.95) { c.fillStyle = NIGHT; c.beginPath(); c.moveTo(x2 + 4, yy); c.lineTo(x2 - 26, yy - 18); c.lineTo(x2 - 26, yy + 18); c.fill(); } text('Month 1 sales reach the bank', (x1 + x2) / 2, yy - 26, 38, { a: k }); }
      } else {
        base('Cash in the bank at the end of each month', n > 4 ? 'Customers pay three months after the sale' : 'Customers pay two months after the sale');
        var hi = 215, lo = -125, Y = function (v) { return 230 + (hi - v) / (hi - lo) * 540; }, m = n === 5 ? ez((t - 1) / 1.6) : n > 5 ? 1 : 0;
        for (i = 0; i < 7; i++) {
          var v = A[i] + (Z[i] - A[i]) * m; k = n === 4 ? ez((t - 0.2 - i * 0.28) / 0.5) : 1; x = 130 + i * 240;
          rect(x, Y(Math.max(0, v * k)), 170, Math.abs(Y(v * k) - Y(0)), v < 0 ? SKY : BLUE);
          text(fmt(Math.round(v)), x + 85, v < 0 ? Y(v) + 50 : Y(v) - 18, 48, { a: k });
          text(i ? 'Month ' + i : 'Start', x + 85, v < -8 ? Y(0) - 20 : Y(0) + 44, 32, { w: 500, f: SOFT });
        }
        line(110, Y(0), 1810, Y(0), INK, 3);
        if (n >= 6) { k = n > 6 ? 1 : ez((t - 0.4) / 0.7); [25, 30, 35, 40, 45, 50].forEach(function (p, j) { text('Profit +' + p, 130 + (j + 1) * 240 + 85, Y(150) , 36, { a: j > 1 ? k : 0, f: SOFT, w: 500 }); }); }
      }
    }
  };
  window.frame = function (v, time) {
    var cv = document.querySelector('canvas'); c = cv.getContext('2d');
    var n = 0, t = time; while (n < v.scenes.length - 1 && t >= v.scenes[n][0]) { t -= v.scenes[n][0]; n++; }
    var last = n === v.scenes.length - 1;
    if (!n || last) { card(v, t, last); return; }
    scene[v.id](n, t);
    rect(0, 890, W, 190, PALE); logo(1740, 926, 0.21, 9);
    var z = 52, L = wrap(v.scenes[n][1], z, 500, 1500); L.forEach(function (s, i) { text(s, 120, (L.length > 1 ? 972 : 1003) + i * 64, z, { al: 'left', f: INK, w: 500, a: ez(t / 0.35) }); });
  };
})();
