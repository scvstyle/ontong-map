# 공지사항(구글 시트 '공지' 탭, 공개 CSV)을 notice.json으로 복사해요.
# 회사망처럼 구글 문서 주소가 막힌 곳에서도 공지가 보이게 하는 사본이에요(2026-12-23). 가격 갱신 때 같이 돌아요.
import csv, io, json, sys, time, urllib.request

URL = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vR02S05XWBJTVHn3-NvFcpvwwSJROkS4ajWewRQBKNoQaGJxJ-2N0kLBwkrGW_9b7JBYwLt9ERTLEfr/pub?gid=979894872&single=true&output=csv'

def main():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL + '&t=' + str(int(time.time())), timeout=30) as r:
                rows = [x[:3] for x in csv.reader(io.StringIO(r.read().decode('utf-8'))) if any(x)]
            break
        except Exception as e:
            print('retry', e, file=sys.stderr); time.sleep(3)
    else:
        print('공지를 못 읽음: 그대로 둠'); return
    # 머리글이 다르거나 비어 있으면(로그인 화면 등) 덮어쓰지 않아요
    if len(rows) < 2 or rows[0][:3] != ['날짜', '제목', '내용']:
        print('공지 형식이 달라요: 그대로 둠', rows[:1]); return
    json.dump(rows, open('notice.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(rows) - 1, '건')

main()
