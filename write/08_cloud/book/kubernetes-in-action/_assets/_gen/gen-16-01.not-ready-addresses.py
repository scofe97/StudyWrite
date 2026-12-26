# 16-01 §3 — 부팅 순환 교착과 publishNotReadyAddresses 해제
# 기본값(false)에서 DNS 미등록 → rs.initiate 실패 → NotReady 유지 → DNS 미등록 순환을
# 시계방향 인과 고리로 보이고, publishNotReadyAddresses: true 후 운영자 rs.initiate 실행으로
# 교착을 푸는 구조를 대조한다.
# 타입 스펙: type-dependency — 세 상태가 서로를 막는 순환 의존 고리와 차단 장치.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, INFO, MUTED, SOFT, PAPER2, RULE, KR, MONO

W, H = 920, 520
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "부팅 순환 교착과 DNS 공개 해제",
    "기본값에서는 Ready 파드만 DNS에 등록돼 초기화와 Ready가 서로를 막는다. publishNotReadyAddresses: true로 DNS를 먼저 연 뒤 사람이 rs.initiate를 실행해 교착을 푼다.",
    "publishNotReadyAddresses 미설정 시 부팅 실패 경로와 수동 초기화 해제 흐름",
)

# 왼쪽 밴드: 닫힌 순환 교착
d.box(24, 96, 548, 360, PAPER2, RULE, 0.9, 8)
d.t(40, 120, "기본값 (false) · 닫힌 순환 교착", 13, SOFT, KR, "start", 600)


def bad_node(cx, cy, t1, t2, mono_sub=False):
    nw, nh = 204, 64
    d.box(cx - nw // 2, cy - nh // 2, nw, nh, PAPER2, BAD, 1.2, 6)
    d.t(cx, cy - 4, t1, 13, BAD, KR, "middle", 600)
    d.t(cx, cy + 18, t2, 11 if mono_sub else 12, MUTED, MONO if mono_sub else KR, "middle")


# A(상단), B(우하), C(좌하) — 시계방향 인과: A → B → C → A
bad_node(298, 200, "DNS 레코드 없음", "Ready 파드 0개")
bad_node(450, 368, "rs.initiate 실패", "Host not found", mono_sub=True)
bad_node(146, 368, "파드 NotReady 유지", "MongoDB ping 실패")

# 직각 화살표 3개 (대각선 금지)
# 1) A(298, 232) → B(450, 336)
d.arrow([(356, 232), (356, 268), (450, 268), (450, 332)], BAD, "bad", 1.5)
d.t(462, 304, "1 조회 불가", 12, BAD, KR, "start", 600)

# 2) B(348, 368) → C(248, 368)
d.arrow([(344, 368), (252, 368)], BAD, "bad", 1.5)
d.t(298, 354, "2 미초기화", 12, BAD, KR, "middle", 600)

# 3) C(146, 336) → A(240, 232)
d.arrow([(146, 336), (146, 268), (240, 268), (240, 236)], BAD, "bad", 1.5)
d.t(134, 304, "3 Ready 미달", 12, BAD, KR, "end", 600)

d.t(298, 304, "순환 교착", 12, BAD, KR, "middle", 600)

# 오른쪽 밴드: 고리 차단 장치 (focal 1곳) + 운영자 수동 rs.initiate + Ready 달성
d.box(592, 96, 304, 360, PAPER2, RULE, 0.9, 8)
d.t(608, 120, "해제 장치 · DNS 공개 후 수동 초기화", 13, SOFT, KR, "start", 600)

rcx = 744
d.o.append(f'<rect x="{rcx - 132}" y="140" width="264" height="60" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(rcx, 166, "publishNotReadyAddresses: true", 12, ACC, MONO, "middle", 600)
d.t(rcx, 188, "생성 즉시 파드별 DNS 공개", 12, ACC, KR, "middle")

d.arrow([(rcx, 204), (rcx, 240)], OK, "ok", 1.5)
d.t(rcx + 14, 226, "1 DNS 등록", 12, OK, KR, "start", 600)

d.box(rcx - 132, 244, 264, 60, PAPER2, INFO, 1.2, 6)
d.t(rcx, 270, "사람이 rs.initiate 실행", 13, INFO, KR, "middle", 600)
d.t(rcx, 292, "세 멤버 DNS 조회 · 등록", 12, MUTED, KR, "middle")

d.arrow([(rcx, 308), (rcx, 344)], OK, "ok", 1.5)
d.t(rcx + 14, 330, "2 초기화 완료", 12, OK, KR, "start", 600)

d.box(rcx - 132, 348, 264, 60, PAPER2, OK, 1.2, 6)
d.t(rcx, 374, "리플리카 셋 정상 가동", 13, OK, KR, "middle", 600)
d.t(rcx, 396, "프로브 통과 · 2/2 Ready", 12, MUTED, KR, "middle")

d.legend(476, [("부팅 순환 교착", BAD), ("고리 차단 필드", ACC), ("수동 초기화", INFO), ("교착 해소 결과", OK)])
d.save("16-01-not-ready-addresses.svg")
print("ok")
