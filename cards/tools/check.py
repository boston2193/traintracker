"""Lists recent MBTA rail alerts, and which card the app makes for each one.

Usage: pip install duckdb, then: python3 -I check.py [hours, default 30] [path to cards.json]
KNOWN   the app makes this card by itself. Nothing to do.
UNKNOWN the app gives a "Something weird" card. It needs a drawing and a kind in cards.json.
LOOK    no card, and not an everyday reason. Read it and decide.
The rules are copied from AlertReader in the app (AlertCards.swift). Keep them the same.
"""
import collections,json,re,sys,urllib.request
import duckdb
URL='https://performancedata.mbta.com/lamp/tableau/alerts/LAMP_RT_ALERTS.parquet'
SERIOUS=r"medical|police|passenger|person\b|persons|people|individual|trespass|struck|collision|accident|crash|\bfire\b|smoke|injur|gas (leak|main)|assault|weapon|investigat|emergenc|\bhit\b|sick|\bill\b|unruly|disruptive|disturb|demonstrat|protest|wheelchair|death|fatal|suspicious|bomb|transit official|child|\bman\b|woman|inspect|maintenance (train|work)|preventative"
TRESPASS=r"trespass|unauthorized (person|people|individual)s?\b"
EVERYDAY=r"disabled|mechanical|door|brake|propulsion|pantograph|signal|switch|power|wire|catenary|track (problem|issue|work)|maintenance|construction|disabled train|train (issue|problem)|crew|staffing|headway|spacing|congestion|earlier (issue|problem)"
RULES=[('duck', '\\b(baby )?(duck|duckling|goose|geese|gosling)s?\\b'),
 ('animal', '\\b(swan|turkey|dog|cat|deer|coyote|raccoon|bird|animal|squirrel|fox)s?\\b'),
 ('truckderail', 'derail\\w*[^.]{0,40}\\b(maintenance|track|work)\\b (vehicle|equipment|truck)|(maintenance|track|work) (vehicle|equipment|truck)[^.]{0,15}derail'),
 ('trash', '\\b(trash|garbage) ?(bag|barrel|can|bin)|plastic bag'),
 ('balloon', 'balloon'),
 ('cart', 'shopping (cart|carriage)'),
 ('overshot', 'overshot|overshoot'),
 ('uphill', 'uphill|up the hill'),
 ('sinkhole', 'sinkhole'),
 ('unclean', 'unclean|soiled|biohazard'),
 ('speedo', 'speedometer'),
 ('parade', '\\b(parade|marathon)\\b'),
 ('snow', 'winter storm|\\bsnow'),
 ('bike', '\\b(bicycle|bike|scooter|moped|e-bike)s?\\b[^.]{0,40}(track|right of way|removed)|remove[^.]{0,12}(bicycle|bike|scooter)'),
 ('truck', '\\b(bus|truck)\\b[^.]{0,40}(block|on the track|in the track|right of way)'),
 ('car', '\\b(auto|autos|automobiles?|cars?|vehicles?)\\b[^.]{0,30}(block|on the track|in the track|track area|right of way)|track[^.]{0,20}blocked by an? (auto|car|vehicle)'),
 ('treewire', '\\b(trees?|branch(es)?|limbs?)\\b[^.]{0,40}(wire|catenary)'),
 ('tree', '\\btrees?\\b[^.]{0,30}(track|right of way|block|down|fell|remov)|(downed|fallen) (tree|branch|limb)|tree (branch|limb)'),
 ('ice', '\\b(ice|icing)\\b[^.]{0,20}third rail'),
 ('flood', 'flood|burst pipe|water main'),
 ('rail', '(cracked|broken) rail'),
 ('object', '\\b(object|item|debris|metal sign|a sign|fence|pole)\\b[^.]{0,40}(track|right of way|third rail|fell|block)|remov\\w*[^.]{0,12}(object|item|debris)|object (on|thrown)'),
 ('unknown', 'remov(e|es|ed|ing) (a|an|some) [^.]{2,40}(from|off) the (track|wire|right of way)')]
has=lambda p,s: re.search(p,s,re.I) is not None
def reason(t):
    t=t.replace('\n',' '); m=re.search(r"\b(due to|because of|while|after|for|caused by)\b(.*)",t,re.I)
    if not m: return ''
    s=re.split(r"(?<!\bSt)(?<!\bAve)(?<!\bRd)\.(?:\s|$)",m.group(2))[0]
    return re.split(r"passengers? (?:can|may|should|who)|riders? (?:can|may)|shuttle bus|for alternate",s,flags=re.I)[0]
def label(t,kinds):
    if not has('delay|shuttle|suspend|stand|stopped|held|bypass|hold',t): return None
    if has(TRESPASS,t): return 'trespass'
    why=reason(t)
    for k in kinds:
        if len(k.get('match') or '')>2 and has(k['match'],why): return None if has(SERIOUS,why) else k['id']
    for n,p in RULES:
        if has(p,why): return None if has(SERIOUS.replace('injur|','') if n in ('duck','animal') else SERIOUS,why) else n
    return None if has(SERIOUS,t) or has(EVERYDAY,why or t) else 'LOOK'
if __name__=='__main__':
    hours=float(sys.argv[1]) if len(sys.argv)>1 else 30
    kinds=json.load(open(sys.argv[2]))['kinds'] if len(sys.argv)>2 else []
    urllib.request.urlretrieve(URL,'alerts.parquet')
    q=f"""select "last_modified_datetime"::varchar t,"header_text.translation.text" h,string_agg(distinct "informed_entity.route_id",',') r
      from 'alerts.parquet' where epoch(now())-"last_modified_timestamp"<{hours*3600} and "effect" not like '%ACCESS%'
      and regexp_matches("informed_entity.route_id",'^(Red|Orange|Blue|Mattapan|Green)') group by all order by t"""
    seen=set(); n=0
    for t,h,r in duckdb.sql(q).fetchall():
        if not h or h in seen: continue
        seen.add(h); n+=1; k=label(h,kinds)
        if k: print('UNKNOWN' if k=='unknown' else 'LOOK' if k=='LOOK' else 'KNOWN '+k,'|',t[:16],'|',r,'|',h.replace('\n',' '))
    print(n,'rail alerts read, last',hours,'hours')
