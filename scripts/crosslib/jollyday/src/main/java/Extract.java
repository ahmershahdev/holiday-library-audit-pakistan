// Extract Jollyday national calendars (no subdivision) for South Asian countries, 2007-2026. Writes CSV to stdout.
import de.focus_shift.jollyday.core.*;
import java.util.*;
public class Extract {
  public static void main(String[] a) {
    String[] cc = {"pk","in","bd","lk","np","bt","mv","af"};
    System.out.println("library,version,country,year,date,label,type");
    for (String c : cc) {
      HolidayManager m;
      try { m = HolidayManager.getInstance(ManagerParameters.create(c)); } catch (Exception e) { System.err.println("no calendar: " + c); continue; }
      for (int y = 2007; y <= 2026; y++) {
        List<Holiday> hs = new ArrayList<>(m.getHolidays(java.time.Year.of(y)));
        hs.sort(Comparator.comparing(Holiday::getDate).thenComparing(h -> h.getDescription(Locale.ENGLISH)).thenComparing(h -> h.getType().toString()));  // total order: stable output
        for (Holiday h : hs)
          System.out.println(String.join(",", "jollyday", "2.25.0", c.toUpperCase(Locale.ROOT), ""+y, h.getDate().toString(),
            "\"" + h.getDescription(Locale.ENGLISH).replace("\"","'") + "\"", h.getType().toString()));
      }
    }
  }
}
