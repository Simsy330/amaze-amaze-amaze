// UK inflation explorer: line chart with range presets, crosshair tooltip,
// keyboard navigation, table view and a "worth today" calculator.
// Plain JavaScript and SVG; colours come from the site's CSS variables.
(function () {
  'use strict';

  var root = document.getElementById('explore');
  if (!root) return;

  var SVG_NS = 'http://www.w3.org/2000/svg';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
                'August', 'September', 'October', 'November', 'December'];
  var TARGET = 2;
  var MARGIN = { top: 20, right: 72, bottom: 32, left: 44 };

  var svg = document.getElementById('chart');
  var frame = document.getElementById('chartFrame');
  var tooltip = document.getElementById('tooltipValue').parentNode;
  var tooltipValue = document.getElementById('tooltipValue');
  var tooltipLabel = document.getElementById('tooltipLabel');
  var chips = root.querySelectorAll('.explore-controls .filter-chip');

  var all = [];        // [{key: '2026-10', date: Date, value: 3.6}]
  var shown = [];      // the slice in the current range
  var geom = null;     // scales for the current render
  var focusIndex = -1; // crosshair position (index into shown)

  function monthLabel(point) {
    return MONTHS[point.date.getMonth()] + ' ' + point.date.getFullYear();
  }

  function shortMonth(point) {
    return MONTHS[point.date.getMonth()].slice(0, 3) + ' ' + point.date.getFullYear();
  }

  function pct(value) {
    return value.toFixed(1) + '%';
  }

  function el(name, attrs, parent) {
    var node = document.createElementNS(SVG_NS, name);
    for (var key in attrs) node.setAttribute(key, attrs[key]);
    if (parent) parent.appendChild(node);
    return node;
  }

  // Clean, round tick values covering [min, max]
  function niceTicks(min, max, count) {
    var span = max - min;
    var raw = span / count;
    var magnitude = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * magnitude; })
      .find(function (s) { return span / s <= count; });
    var start = Math.floor(min / step) * step;
    var end = Math.ceil(max / step) * step;
    var ticks = [];
    for (var v = start; v <= end + step / 2; v += step) ticks.push(Math.round(v * 100) / 100);
    return ticks;
  }

  function selectRange(years) {
    if (!years) return all.slice();
    var last = all[all.length - 1].date;
    var cutoff = new Date(last.getFullYear() - years, last.getMonth() + 1, 1);
    return all.filter(function (p) { return p.date >= cutoff; });
  }

  function updateStats() {
    var latest = all[all.length - 1];
    var peak = shown.reduce(function (a, b) { return b.value > a.value ? b : a; });
    var low = shown.reduce(function (a, b) { return b.value < a.value ? b : a; });
    var above = shown.filter(function (p) { return p.value > TARGET; }).length;
    document.getElementById('statLatest').textContent = pct(latest.value);
    document.getElementById('statLatestMonth').textContent = shortMonth(latest);
    document.getElementById('statPeak').textContent = pct(peak.value);
    document.getElementById('statPeakMonth').textContent = shortMonth(peak);
    document.getElementById('statLow').textContent = pct(low.value);
    document.getElementById('statLowMonth').textContent = shortMonth(low);
    document.getElementById('statAbove').textContent =
      Math.round(above / shown.length * 100) + '%';
  }

  function updateTable() {
    var body = document.querySelector('#dataTable tbody');
    body.replaceChildren();
    var byYear = {};
    shown.forEach(function (p) {
      var y = p.date.getFullYear();
      (byYear[y] = byYear[y] || [])[p.date.getMonth()] = p.value;
    });
    Object.keys(byYear).sort().reverse().forEach(function (year) {
      var row = document.createElement('tr');
      var head = document.createElement('th');
      head.scope = 'row';
      head.textContent = year;
      row.appendChild(head);
      for (var m = 0; m < 12; m++) {
        var cell = document.createElement('td');
        var value = byYear[year][m];
        cell.textContent = value === undefined ? '' : value.toFixed(1);
        row.appendChild(cell);
      }
      body.appendChild(row);
    });
  }

  function render() {
    var width = frame.clientWidth;
    var height = Math.max(260, Math.min(400, Math.round(width * 0.5)));
    svg.setAttribute('viewBox', '0 0 ' + width + ' ' + height);
    svg.setAttribute('width', width);
    svg.setAttribute('height', height);

    // Keep <title>/<desc>, clear the rest
    Array.prototype.slice.call(svg.childNodes).forEach(function (n) {
      if (n.nodeName !== 'title' && n.nodeName !== 'desc') svg.removeChild(n);
    });

    var innerW = width - MARGIN.left - MARGIN.right;
    var innerH = height - MARGIN.top - MARGIN.bottom;
    var values = shown.map(function (p) { return p.value; });
    var ticks = niceTicks(Math.min(0, Math.min.apply(null, values)),
                          Math.max(TARGET, Math.max.apply(null, values)), 5);
    var yMin = ticks[0], yMax = ticks[ticks.length - 1];
    var t0 = shown[0].date.getTime(), t1 = shown[shown.length - 1].date.getTime();

    function x(p) { return MARGIN.left + (p.date.getTime() - t0) / (t1 - t0) * innerW; }
    function y(v) { return MARGIN.top + (yMax - v) / (yMax - yMin) * innerH; }
    geom = { x: x, y: y, innerW: innerW, height: height };

    var axes = el('g', { class: 'chart-axes' }, svg);

    // Horizontal gridlines and y labels
    ticks.forEach(function (t) {
      el('line', { x1: MARGIN.left, x2: MARGIN.left + innerW, y1: y(t), y2: y(t),
                   class: t === 0 ? 'chart-baseline' : 'chart-grid' }, axes);
      var label = el('text', { x: MARGIN.left - 8, y: y(t), class: 'chart-tick', 'text-anchor': 'end',
                               'dominant-baseline': 'middle' }, axes);
      label.textContent = t + '%';
    });

    // Year labels along the bottom, spaced to fit
    var firstYear = shown[0].date.getFullYear(), lastYear = shown[shown.length - 1].date.getFullYear();
    var yearsShown = lastYear - firstYear + 1;
    var stepYears = [1, 2, 5, 10].find(function (s) { return yearsShown / s * 48 <= innerW; }) || 10;
    for (var yr = Math.ceil(firstYear / stepYears) * stepYears; yr <= lastYear; yr += stepYears) {
      var tx = x({ date: new Date(yr, 0, 1) });
      if (tx < MARGIN.left - 1) continue;
      el('line', { x1: tx, x2: tx, y1: MARGIN.top + innerH, y2: MARGIN.top + innerH + 4, class: 'chart-grid' }, axes);
      var yl = el('text', { x: tx, y: MARGIN.top + innerH + 18, class: 'chart-tick', 'text-anchor': 'middle' }, axes);
      yl.textContent = yr;
    }

    // 2% target reference line, labelled at the right
    el('line', { x1: MARGIN.left, x2: MARGIN.left + innerW, y1: y(TARGET), y2: y(TARGET), class: 'chart-reference' }, axes);
    var targetLabel = el('text', { x: MARGIN.left + innerW + 6, y: y(TARGET), class: 'chart-note',
                                   'dominant-baseline': 'middle' }, axes);
    targetLabel.textContent = '2% target';

    // Area wash and line
    var linePath = shown.map(function (p, i) { return (i ? 'L' : 'M') + x(p).toFixed(1) + ',' + y(p.value).toFixed(1); }).join('');
    var areaPath = linePath + 'L' + x(shown[shown.length - 1]).toFixed(1) + ',' + y(0) +
                   'L' + x(shown[0]).toFixed(1) + ',' + y(0) + 'Z';
    el('path', { d: areaPath, class: 'chart-area' }, svg);
    el('path', { d: linePath, class: 'chart-line' }, svg);

    // End dot and latest value label
    var last = shown[shown.length - 1];
    el('circle', { cx: x(last), cy: y(last.value), r: 4, class: 'chart-dot' }, svg);
    var endLabel = el('text', { x: x(last) + 8, y: y(last.value), class: 'chart-end-label',
                                'dominant-baseline': 'middle' }, svg);
    endLabel.textContent = pct(last.value);
    // Nudge the target label away if the end label sits on top of it
    if (Math.abs(y(last.value) - y(TARGET)) < 14) {
      targetLabel.setAttribute('y', y(TARGET) + (y(last.value) < y(TARGET) ? 12 : -12));
    }

    // Crosshair (hidden until hover/focus)
    var cross = el('g', { class: 'chart-crosshair', visibility: 'hidden' }, svg);
    el('line', { y1: MARGIN.top, y2: MARGIN.top + innerH, class: 'chart-crossline' }, cross);
    el('circle', { r: 4, class: 'chart-dot' }, cross);
    geom.cross = cross;

    if (focusIndex >= shown.length) focusIndex = shown.length - 1;
    if (focusIndex >= 0) showPoint(focusIndex);
  }

  function showPoint(i) {
    focusIndex = i;
    var p = shown[i];
    var cx = geom.x(p), cy = geom.y(p.value);
    var cross = geom.cross;
    cross.setAttribute('visibility', 'visible');
    cross.firstChild.setAttribute('x1', cx);
    cross.firstChild.setAttribute('x2', cx);
    cross.lastChild.setAttribute('cx', cx);
    cross.lastChild.setAttribute('cy', cy);

    tooltipValue.textContent = pct(p.value);
    tooltipLabel.textContent = monthLabel(p);
    tooltip.hidden = false;
    var scale = frame.clientWidth / parseFloat(svg.getAttribute('width'));
    var left = cx * scale + 12;
    if (left + tooltip.offsetWidth > frame.clientWidth) left = cx * scale - tooltip.offsetWidth - 12;
    tooltip.style.left = left + 'px';
    tooltip.style.top = Math.max(0, cy * scale - tooltip.offsetHeight - 10) + 'px';
  }

  function hidePoint() {
    if (geom && geom.cross) geom.cross.setAttribute('visibility', 'hidden');
    tooltip.hidden = true;
  }

  function nearestIndex(clientX) {
    var rect = svg.getBoundingClientRect();
    var px = (clientX - rect.left) * (parseFloat(svg.getAttribute('width')) / rect.width);
    var best = 0, bestDist = Infinity;
    shown.forEach(function (p, i) {
      var d = Math.abs(geom.x(p) - px);
      if (d < bestDist) { bestDist = d; best = i; }
    });
    return best;
  }

  svg.addEventListener('pointermove', function (e) { showPoint(nearestIndex(e.clientX)); });
  svg.addEventListener('pointerleave', function () { if (document.activeElement !== svg) hidePoint(); });
  svg.addEventListener('focus', function () { showPoint(focusIndex >= 0 ? focusIndex : shown.length - 1); });
  svg.addEventListener('blur', hidePoint);
  svg.addEventListener('keydown', function (e) {
    var step = { ArrowLeft: -1, ArrowRight: 1, PageUp: -12, PageDown: 12 }[e.key];
    if (e.key === 'Home') step = -shown.length;
    if (e.key === 'End') step = shown.length;
    if (step === undefined) return;
    e.preventDefault();
    showPoint(Math.max(0, Math.min(shown.length - 1, (focusIndex < 0 ? shown.length - 1 : focusIndex) + step)));
  });

  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
      shown = selectRange(parseInt(chip.dataset.years, 10));
      focusIndex = -1;
      hidePoint();
      updateStats();
      updateTable();
      render();
    });
  });

  var resizeTimer;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(render, 100);
  });

  // "What's it worth today?" calculator
  function setUpCalculator(data) {
    var amount = document.getElementById('calcAmount');
    var year = document.getElementById('calcYear');
    var result = document.getElementById('calcResult');
    var latest = data.index_latest;
    var latestPoint = { date: new Date(+latest.month.slice(0, 4), +latest.month.slice(5) - 1, 1) };
    document.getElementById('calcLatestMonth').textContent = monthLabel(latestPoint);

    Object.keys(data.index_annual).sort().reverse().forEach(function (y) {
      var option = document.createElement('option');
      option.value = y;
      option.textContent = y;
      year.appendChild(option);
    });
    year.value = '2000';

    var money = new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' });
    function update() {
      var value = parseFloat(amount.value);
      if (!isFinite(value) || value < 0) { result.textContent = 'Enter an amount in pounds.'; return; }
      var then = data.index_annual[year.value];
      var now = value * latest.value / then;
      var change = (latest.value / then - 1) * 100;
      result.replaceChildren();
      var strong = document.createElement('strong');
      strong.textContent = money.format(now);
      result.append(money.format(value) + ' in ' + year.value + ' is about ', strong,
                    ' in ' + monthLabel(latestPoint) + ' prices: ' +
                    (change >= 0 ? 'up ' : 'down ') + Math.abs(change).toFixed(0) + '%.');
    }
    amount.addEventListener('input', update);
    year.addEventListener('change', update);
    update();
  }

  fetch(root.dataset.src)
    .then(function (r) { return r.json(); })
    .then(function (data) {
      all = data.rate_monthly.map(function (row) {
        var parts = row[0].split('-');
        return { key: row[0], date: new Date(+parts[0], +parts[1] - 1, 1), value: row[1] };
      });
      shown = all.slice();
      updateStats();
      updateTable();
      render();
      setUpCalculator(data);
    })
    .catch(function () {
      frame.textContent = 'The chart data could not be loaded. Please try again later.';
    });
})();
