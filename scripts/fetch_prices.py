# 오피넷 '반경 내 주유소' API로 대전·세종 주유소·충전소 가격을 모아 prices.json에 저장해요.
# GitHub Actions에서 하루 몇 번 실행돼요. 키는 저장소 Secret(OPINET_KEY)에서 받아요.
import json, os, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

KEY = os.environ.get('OPINET_KEY', '').strip()
KST = timezone(timedelta(hours=9))
RADIUS = 5000
OIL, LPG = ['B027', 'D047'], ['K015']   # 휘발유, 경유 / 자동차부탄(LPG)
# 지역마다 (이름, 이만큼은 나와야 정상인 곳 수, [(유종, KATEC 좌표 원들)]). 원은 반경 4.7km로 지도 속 모든 곳을 덮어요
# 무료 키는 하루 300건까지예요. 한 번에 대전 27 + 세종 13 = 40건, 하루 6번이면 240건 → 원을 늘리거나 더 자주 돌리기 전에 꼭 계산할 것
AREAS = [
    ('대전', 100, [(OIL+LPG, [[345924, 415781], [345924, 424281], [339424, 414781], [347924, 411781], [336424, 405781], [336924, 420781], [348924, 413281], [348424, 406281], [344424, 427281]])]),
    ('세종', 30, [(OIL, [[342283, 436799], [334283, 446299], [331783, 435799], [335783, 442799], [335283, 431799], [325283, 454799]]),   # 오피넷의 세종 주유소 64곳 모두(2027-01-02)
                 (LPG, [[335783, 445799]])]),   # 북세종LPG충전소(여민전 되는 충전소는 이곳뿐)
]

def call(prod, x, y):
    q = urllib.parse.urlencode({'out': 'json', 'x': x, 'y': y, 'radius': RADIUS, 'sort': 2, 'prodcd': prod, 'certkey': KEY})
    for attempt in range(3):
        try:
            with urllib.request.urlopen('https://www.opinet.co.kr/api/aroundAll.do?' + q, timeout=30) as r:
                return json.loads(r.read().decode('utf-8'))['RESULT']['OIL']
        except Exception as e:
            print('retry', prod, x, y, e, file=sys.stderr); time.sleep(3)
    raise SystemExit('오피넷 호출 실패')

# GitHub 예약 실행은 Apps Script가 못 돌 때를 위한 예비예요. 이미 새로 받았거나 밤이면 쉬어요(하루 300건 한도)
def rest():
    if os.environ.get('GITHUB_EVENT_NAME') != 'schedule': return False
    now = datetime.now(KST)
    try: age = (now-datetime.strptime(json.load(open('prices.json', encoding='utf-8'))['updated'], '%Y-%m-%d %H:%M').replace(tzinfo=KST)).total_seconds()/3600
    except Exception: return False
    return now.hour < 6 or age < 3.5

def main():
    if not KEY:
        print('OPINET_KEY 없음: 건너뜀'); return
    if rest():
        print('이미 새로 받았거나 밤이에요: 건너뜀'); return
    st = {}
    for name, least, parts in AREAS:
        got = set()
        for prods, circles in parts:
            for prod in prods:
                for x, y in circles:
                    for o in call(prod, x, y):
                        got.add(o['UNI_ID'])
                        s = st.setdefault(o['UNI_ID'], {'n': o['OS_NM'], 'b': o.get('POLL_DIV_CD') or o.get('POLL_DIV_CO'), 'x': round(float(o['GIS_X_COOR']), 1), 'y': round(float(o['GIS_Y_COOR']), 1), 'p': {}})
                        if o.get('PRICE'): s['p'][prod] = int(float(o['PRICE']))
                    time.sleep(0.3)
        if len(got) < least:
            raise SystemExit(f'{name} 결과가 너무 적어요({len(got)}곳): 덮어쓰지 않아요')
    now = datetime.now(KST).strftime('%Y-%m-%d %H:%M')
    json.dump({'updated': now, 'st': st}, open('prices.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print(now, len(st), 'stations')

main()
