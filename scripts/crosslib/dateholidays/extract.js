// Extract date-holidays national calendars (no subdivision) for South Asian countries, 2007-2026. CSV to stdout.
// Convention (fixed 2026-12-14): a holiday covers its nominal civil date (h.date, local) and the
// following whole days of its duration; the evening start that the Hijri plugin models (18:00 the day before) is not
// counted as a holiday day. Years 2006-2026 are queried and every day is assigned to its own year, so holidays that
// cross 31 December keep their January days. Durations are rounded to whole days; any rounding is logged to stderr.
require('temporal-polyfill/global');
const Holidays = require('date-holidays');
const v = require('date-holidays/package.json').version;
const q = s => '"' + String(s).replace(/"/g, "'") + '"';
const DAY = 864e5;
console.log('library,version,country,year,date,label,type');
for (const c of ['PK','IN','BD','LK','NP','BT','MV','AF']) {
  const hd = new Holidays();
  if (!hd.init(c, {languages: ['en'], types: ['public','bank','school','optional','observance']})) { console.error('no calendar: ' + c); continue; }
  hd.setLanguages('en');
  const out = [];
  for (let y = 2006; y <= 2026; y++) {
    for (const h of hd.getHolidays(y, 'en')) {
      const ms = h.end - h.start;
      const n = Math.max(1, Math.round(ms / DAY));  // whole civil days; a 23/25-hour day (e.g. a rule with a time) counts as 1
      if (Math.abs(ms - n * DAY) > 2 * 36e5) throw new Error(`unexpected duration ${c} ${h.date} ${h.name} ${ms}`);
      if (ms !== n * DAY) console.error(`rounded ${c} ${h.date} ${h.name} ${ms / 36e5}h -> ${n} day(s)`);
      const first = Date.parse(h.date.slice(0, 10) + 'T00:00:00Z');
      for (let i = 0; i < n; i++) {
        const d = new Date(first + i * DAY).toISOString().slice(0, 10);
        const yy = +d.slice(0, 4);
        if (yy >= 2007 && yy <= 2026) out.push([d, h.name, h.type]);
      }
    }
  }
  const seen = new Set();
  out.sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0);
  for (const [d, name, type] of out) {
    const k = d + '|' + name + '|' + type;
    if (seen.has(k)) continue; seen.add(k);
    console.log(['date-holidays', v, c, d.slice(0, 4), d, q(name), type].join(','));
  }
}
