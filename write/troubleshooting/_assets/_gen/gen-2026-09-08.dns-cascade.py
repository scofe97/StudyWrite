# 2026-09-08 B 문항 — 하위 서비스 하나의 타임아웃이 클러스터 전면 장애가 되기까지.
# 논지는 두 가지다. 단계마다 배수가 곱해진다는 점과, DNS 장애 이후 지속 고부하로
# 크래시 루프가 유지된다는 점(일반화 가설: 미차단 시 404·재시도 되먹임)이다.
# focal 은 CoreDNS — 여기가 끊어지는 지점이자 복구 지점이다.
# 타입 스펙: type-flowchart — 1~7 단계 흐름, 오른쪽 증폭 배수, 왼쪽 지속 부하·되먹임 경로.
#   loop 형태를 검토했으나 기각. 원형 링과 중앙 허브가 아니라 한 방향으로 끝나는
#   경로에 지속 부하·되먹임 화살표가 곁가지로 붙은 형태다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dd import D, ACC, MUTED, SOFT, INK, BAD, INFO, WARN, PAPER2, RULE, KR, MONO

W, H = 840, 704
CX, NW, NH = 256, 328, 56
Y0, GAP = 112, 76

d = D(W, H, "TROUBLESHOOTING DRILL · 2026-09-08 B",
      "작은 실패가 전면 장애가 되기까지",
      "핵심이 아닌 하위 서비스 하나의 타임아웃이 7단계 증폭을 거쳐 클러스터 전체 이름 해석을 "
      "무너뜨린 경로. 왼쪽 점선은 사고 기록의 지속 고부하 질의와 미차단 시 "
      "되먹임 가설을 구분해 보인다. 강조된 CoreDNS 가 병목이자 복구 지점이다.",
      lead="아무도 큰 실수를 하지 않았고 흔한 기본값들이 곱해졌습니다")

# (번호, 제목, 부제, 오른쪽 배수, 오른쪽 보조, 색)
STEPS = [
    ("1", "부가 정보 서비스 타임아웃", "시작 트리거 · 비핵심 의존", None, None, INFO),
    ("2", "집계 계층 404 반환", "타임아웃을 503 대신 404 로 응답", "일시 장애 신호 누락", None, WARN),
    ("3", "클라이언트 재시도 급증", "사용자 · CDN · 앱 클라이언트", "요청 × N", None, WARN),
    ("4", "빈번한 이름 해석", "짧은 커넥션 수명 · DNS 캐시 없음", "해석 × 하위 서비스 수", None, WARN),
    ("5", "search 경로 확장", "ClusterFirst · ndots:5", "질의 × 10", "search 4+1 × A/AAAA", WARN),
    ("6", "CoreDNS OOMKilled", "requests/limits 100Mi · 과거 사용량", "크래시 루프", None, ACC),
    ("7", "클러스터 전면 해석 불가", "모든 Pod · 내부 모니터링 공유", None, None, BAD),
]

def y(k):
    return Y0 + k * GAP

for k, (num, name, sub, mult, msub, c) in enumerate(STEPS):
    yy = y(k)
    if c is ACC:
        d.tone(CX, yy, NW, NH, ACC, 6)
    elif c is BAD:
        d.tone(CX, yy, NW, NH, BAD, 6)
    else:
        d.box(CX, yy, NW, NH, PAPER2, RULE, 0.9, 6)

    # 단계 번호 배지 (상자 내부 중첩, 1~7 아라비아 숫자)
    d.tone(CX + 12, yy + 16, 24, 24, c, 10, op="22", sw=1.0)
    d.t(CX + 24, yy + 32, num, 12, c, MONO, "middle", 600)

    col = c if c in (ACC, BAD) else INK
    d.t(CX + 46, yy + 24, name, 13, col, KR, "start", 600)
    d.t(CX + 46, yy + 42, sub, 11, MUTED, KR, "start")

    if k < len(STEPS) - 1:
        d.arrow([(CX + NW // 2, yy + NH), (CX + NW // 2, y(k + 1) - 4)], MUTED, "ar", 1.3)

    if mult:
        mcol = ACC if c is ACC else WARN
        if msub:
            d.t(CX + NW + 16, yy + 24, mult, 11, mcol, KR, "start", 600)
            d.t(CX + NW + 16, yy + 42, msub, 11, MUTED, MONO, "start")
        else:
            d.t(CX + NW + 16, yy + NH // 2 + 4, mult, 11, mcol, KR, "start")

# 왼쪽 점선 경로 — 사고 기록(지속 고부하 → CoreDNS)과 일반화 가설(미차단 시 404 되먹임) 분리
lx = 224
y_last = y(6) + NH // 2
y_oom = y(5) + NH // 2
y_404 = y(1) + NH // 2

d.path(f"M {CX} {y_last} L {lx} {y_last} L {lx} {y_oom} L {CX - 4} {y_oom}", BAD, 1.3, "bad", "4 3")
d.path(f"M {lx} {y_oom} L {lx} {y_404} L {CX - 4} {y_404}", BAD, 1.2, "bad", "4 3")

# 회전 없는 가로 라벨 (한글 뒤집힘 및 transform 미검사 한계 방지)
d.t(lx - 12, 562, "실제: 지속 고부하 질의", 11, BAD, KR, "end", 600)

d.t(lx - 12, 336, "가설: 미차단 시 되먹임", 11, BAD, KR, "end", 600)
d.t(lx - 12, 352, "해석 실패 → 404 · 재시도", 11, MUTED, KR, "end")

d.legend(H - 52, [
    ("시작 트리거", INFO),
    ("증폭 단계", WARN),
    ("병목·복구", ACC),
    ("장애(점선: 지속·되먹임)", BAD),
])
d.save(os.path.join(os.path.dirname(__file__), "..", "2026-09-08.dns-cascade.svg"))
print("ok dns-cascade")
