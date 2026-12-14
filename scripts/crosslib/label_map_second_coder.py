import csv
FFFD='\ufffd'
rows=set()
for f,filt in [("library_pyholidays.csv",lambda r:True),("library_dateholidays.csv",lambda r:r['type']=="public"),("library_jollyday.csv",lambda r:r['type']=="PUBLIC_HOLIDAY")]:
    for r in csv.DictReader(open(f,encoding='utf-8')):
        if r['country'] in ('PK','IN','BD','LK','MV','AF') and filt(r):
            rows.add((r['country'],r['library'],r['label']))
def norm(s):
    s=s.replace(FFFD,"'").replace('\u2019',"'")
    for suf in [' (estimated)']:
        if s.endswith(suf): s=s[:-len(suf)]
    return s
M={}  # (country, normalized label) -> (key, note)
def add(c,key,labels,note=''):
    for l in labels: M[(c,l)]=(key,note)
# common Islamic
for c in ['PK','IN','BD','LK','MV','AF']:
    add(c,'eid_ul_fitr',['Eid al-Fitr','Eid ul-Fitr','End of Ramadan (Eid al-Fitr)','Id-Ul-Fitr (Ramazan Festival Day)'])
    add(c,'eid_ul_adha',['Eid al-Adha','Eid ul-Adha','Feast of the Sacrifice (Eid al-Adha)','Id-Ul-Alha (Hadji Festival Day)'])
    add(c,'eid_ul_fitr',['Eid ul-Fitr day 2','Eid ul-Fitr day 3','Eid al-Fitr Holiday'],'additional day of multi-day holiday')
    add(c,'eid_ul_adha',['Eid ul-Adha day 2','Eid ul-Adha day 3','Eid al-Adha Holiday'],'additional day of multi-day holiday')
    add(c,'ashura',['Ashura','Day of Ashura'])
    add(c,'mawlid',["Prophet's Birthday",'Mawlid an-Nabi','Birthday of Muhammad (Mawlid)',"Milad-Un-Nabi (Holy Prophet's Birthday)"])
    add(c,'arafat_day',['Day of Arafah','Arafaat'])
    add(c,'ramadan_start',['First Day of Ramadan'])
    add(c,'labour_day',["International Workers' Day","International Worker's Day",'Labour Day','Labour day','Labor Day','May Day'])
    add(c,'christmas',['Christmas Day','Christmas'])
    add(c,'good_friday',['Good Friday'])
    add(c,'independence_day',['Independence Day'])
add('AF','independence_day',['Afghanistan Independence Day'])
add('AF','american_withdrawal_day',['American Withdrawal Day'])
add('AF','american_withdrawal_day',['Departure Day'],'meaning inferred: label generic; dates fall on Aug 31 (US withdrawal date)')
add('AF','islamic_emirate_victory_day',['Islamic Emirate Victory Day'])
add('AF','islamic_emirate_victory_day',['Wars end in Europe'],'UNSURE: label means V-E Day (May 8) but dates fall on Aug 15 every year (date of Islamic Emirate Victory Day); keyed by date')
add('AF','liberation_day',['Liberation Day'])
add('AF','martyrs_day',["Martyrs' Day"])
add('AF','mujahideen_victory_day',["Mojahedin's Victory Day",'Mujahideen Victory Day'])
add('AF','nowruz',['Nowruz'])
# BD
add('BD','bengali_new_year',["Bengali New Year's Day",'Bengali New Year'])
add('BD','buddha_purnima',["Buddha's Birthday"])
add('BD','durga_puja',['Durga Puja'])
add('BD','independence_day',['Independence and National Day'])
add('BD','janmashtami',['Krishna Janmashtami'])
add('BD','language_martyrs_day',["Language Martyrs' Day","Martyrs' Day and International Mother Language Day",'International Mother Language Day'])
add('BD','sheikh_mujib_birthday',["Mujib's Birthday & Children's Day","Sheikh Mujibur Rahman's Birthday"])
add('BD','national_mourning_day',['National Mourning Day'])
add('BD','victory_day',['Victory Day'])
add('BD','july_mass_uprising_day',['July Mass Uprising Day'])
add('BD','jumatul_wida',["Jumu'atul-Wida"])
add('BD','laylat_al_qadr',['Laylat al-Qadr'])
add('BD','shab_e_barat',["Mid-Sha'ban"])
add('BD','national_revolution_solidarity_day',['National Revolution and Solidarity Day'])
add('BD','special_public_holiday',['Public Holiday'],'UNSURE: generic ad-hoc label; dates 2024-01-07 and 2024-08-05..07 may be different occasions')
add('BD','ramadan_start',['Ramadan'],'meaning inferred: bare label; dates fall on 1 Ramadan (match first-day-of-Ramadan dates in other libraries)')
# IN
add('IN','ambedkar_jayanti',['Ambedkar Jayanti',"Dr. B. R. Ambedkar's Birthday"])
add('IN','gandhi_jayanti',['Gandhi Jayanti',"Mahatma Gandhi's Birthday",'Ghandis birthday'])
add('IN','republic_day',['Republic Day'])
add('IN','buddha_purnima',['Buddha Purnima'])
add('IN','diwali',['Diwali'])
add('IN','dussehra',['Dussehra'])
add('IN','guru_nanak_jayanti',["Guru Nanak's Birthday"])
add('IN','holi',['Holi'])
add('IN','janmashtami',['Janmashtami (Vaishnava)'])
add('IN','maha_shivaratri',['Maha Shivaratri'])
add('IN','mahavir_jayanti',["Mahavira's Birthday"])
add('IN','ram_navami',['Ram Navami'])
# LK
for p,lbls in {'adhi_binara':['Adhi Binara'],'adhi_esala':['Adhi Esala'],'adhi_poson':['Adhi Poson'],'adhi_vap':['Adhi Vap'],
    'bak':['Bak'],'binara':['Binara'],'duruthu':['Duruthu'],'esala':['Esala'],'il':['Il'],'medin':['Madin','Medin'],
    'navam':['Navam','Nawam'],'nikini':['Nikini'],'poson':['Poson'],'unduvap':['Unduvap'],'vap':['Vap'],'vesak':['Vesak']}.items():
    add('LK',p+'_poya',[x+' Full Moon Poya Day' for x in lbls])
add('LK','adhi_vesak_poya',['Adhi Vesak Full Mon Poya Day'],'label typo "Mon" in source')
add('LK','day_before_sinhala_tamil_new_year',['Day before Sinhala and Tamil New Year','Day Before Sinhala and Tamil New Year'])
add('LK','sinhala_tamil_new_year',['Sinhala and Tamil New Year'])
add('LK','day_after_vesak_poya',['Day following Vesak Full Moon Poya Day','Day Following Vesak Full Moon Poya Day'])
add('LK','deepavali',['Deepavali Festival Day','Diwali'])
add('LK','maha_shivaratri',['Mahasivarathri Day','Maha Sivarathri Day'])
add('LK','independence_day',['National Day'],'LK National Day = Independence Day (4 Feb)')
add('LK','new_years_day',["New Year's Day"])
add('LK','thai_pongal',['Tamil Thai Pongal Day'])
add('LK','special_public_holiday',['Special Public Holiday'],'UNSURE: generic ad-hoc label covering different occasions')
add('LK','labour_day',['Labour Day and Vesak Full Moon Poya Day'],'UNSURE: combined label; dates all fall on May 1 so keyed labour_day; label also names vesak_poya')
# MV
add('MV','islamic_new_year',['Islamic New Year'])
add('MV','national_day',['National Day','National Day (Qaumee Dhuvas)'])
add('MV','new_years_day',["New Year's Day"])
add('MV','republic_day',['Republic Day'])
add('MV','embraced_islam_day',['The Day Maldives Embraced Islam'])
add('MV','victory_day',['Victory Day'])
add('MV','victory_day',['Wars end in Europe'],'UNSURE: label means V-E Day (May 8) but dates fall on Nov 3 (Maldives Victory Day); keyed by date')
add('MV','independence_day',['Independence Day (Day 2)'],'additional day of multi-day holiday')
add('MV','ramadan_start',['Ramadan'],'meaning inferred: bare label; dates fall on 1 Ramadan (match first-day-of-Ramadan dates in other libraries)')
# PK
add('PK','benazir_bhutto_martyrdom_day',["Benazir Bhutto's Martyrdom Day"])
add('PK','general_election_day',['General Election Day'])
add('PK','iqbal_day',['Iqbal Day'])
add('PK','kashmir_solidarity_day',['Kashmir Day','Kashmir Solidarity Day'])
add('PK','love_for_prophet_day',['Love for the Prophet Day'])
add('PK','pakistan_day',['Pakistan Day'])
add('PK','quaid_e_azam_day',['Quaid-e-Azam Day'])
add('PK','youm_e_takbeer',['Youm-e-Takbeer'])
out=[];miss=[]
for c,lib,l in sorted(rows):
    k=M.get((c,norm(l)))
    if not k: miss.append((c,lib,l)); continue
    note=k[1]
    if l.endswith(' (estimated)'): note=('; '.join(x for x in [note,'estimated variant of base label'] if x))
    out.append((c,lib,l,k[0],note))
if miss: print('MISSING',miss); raise SystemExit
with open('label_map_southasia_claude.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['country','library','library_label','holiday_key','note']); w.writerows(out)
# verify
back=list(csv.DictReader(open('label_map_southasia_claude.csv',encoding='utf-8')))
keys=[(r['country'],r['library'],r['library_label']) for r in back]
assert len(keys)==len(set(keys)) and set(keys)==rows
print('rows',len(back))
from collections import defaultdict
d=defaultdict(set)
for r in back: d[r['country']].add(r['holiday_key'])
print({c:len(v) for c,v in sorted(d.items())})
for r in back:
    if 'UNSURE' in r['note'] or 'inferred' in r['note']: print(r['country'],r['library'],r['library_label'],'->',r['holiday_key'])
