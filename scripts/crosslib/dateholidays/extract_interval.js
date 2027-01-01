// Emit one CSV row per local civil date touched by each holiday's [start, end).
// caldate builds some endpoints using the process time zone, so the zone is fixed here.
process.env.TZ = 'Asia/Karachi';
require('temporal-polyfill/global');
const Holidays = require('date-holidays');
const { version } = require('date-holidays/package.json');

const countries = ['PK', 'IN', 'BD', 'LK', 'NP', 'BT', 'MV', 'AF'];
const types = ['public', 'bank', 'school', 'optional', 'observance'];
const firstYear = 2007;
const lastYear = 2026;

function localDate(milliseconds, timeZone) {
  return Temporal.Instant.fromEpochMilliseconds(milliseconds)
    .toZonedDateTimeISO(timeZone).toPlainDate();
}

function compareRows(a, b) {
  if (a === b) return 0;
  return a < b ? -1 : 1;
}

function csvRow(fields) {
  return fields.map(field => {
    const value = String(field);
    return /[",\r\n]/.test(value) ? '"' + value.replace(/"/g, '""') + '"' : value;
  }).join(',');
}

console.log('library,version,country,year,date,label,type');
for (const country of countries) {
  const calendar = new Holidays();
  if (!calendar.init(country, { languages: ['en'], types })) continue;
  calendar.setLanguages('en');
  const [timeZone] = calendar.getTimezones();
  const rows = new Set();
  // Match the nominal extractor's queries, including the previous December.
  for (let year = firstYear - 1; year <= lastYear; year++) {
    for (const holiday of calendar.getHolidays(year, 'en')) {
      const start = holiday.start.getTime();
      const end = holiday.end.getTime();
      if (!(start < end)) {
        throw new Error(`Invalid interval for ${country} ${holiday.date} ${holiday.name}`);
      }
      // The endpoints have millisecond precision. A midnight end excludes that date.
      const last = localDate(end - 1, timeZone);
      for (let day = localDate(start, timeZone); Temporal.PlainDate.compare(day, last) <= 0;
        day = day.add({ days: 1 })) {
        if (day.year >= firstYear && day.year <= lastYear) {
          rows.add(csvRow(['date-holidays', version, country, day.year, day, holiday.name, holiday.type]));
        }
      }
    }
  }
  for (const row of [...rows].sort(compareRows)) console.log(row);
}
