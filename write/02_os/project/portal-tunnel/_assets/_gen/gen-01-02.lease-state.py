# 타입 스펙: type-state
# 사실 출처: portal-tunnel (129b6de5)
#   portal/lease.go:27-35,136,152,184,201-249,337,593,722,872,1050-1135
#   portal/record.go:19-44,71-134,166-174
#   portal/transport/datagram_session.go:116-164
#   e2e/tcp_lifecycle_test.go:191-250
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import D, PAPER2, INK, MUTED, RULE, OK, WARN, BAD, INFO, ACC, KR, MONO

W, H = 920, 520
d = D(
    W,
    H,
    "PORTAL-TUNNEL · LEASE LIFECYCLE & REVOCATION",
    "임대 수명주기와 취소 전파 상태 머신",
    "SIWE 챌린지, fail-closed 등록 격리, 라우팅 활성과 갱신 유지, 취소 전파 및 5분 포트 유예 정리 흐름",
    lead="갱신(Renew)은 활성 브리지를 보존하고 만료·해제·차단·종료는 브리지와 leaseDone을 즉시 닫습니다",
)

# 시작 기호
sx, sy = 36, 196
d.o.append(f'<circle cx="{sx}" cy="{sy}" r="6" fill="{INK}"/>')
d.t(sx, sy - 14, "시작", 12, MUTED, KR, "middle")

# 상태 1: 챌린지 대기
s1_x, s1_y, s1_w, s1_h = 120, 160, 188, 72
d.box(s1_x, s1_y, s1_w, s1_h, fill=PAPER2, stroke=INFO, sw=1.2, r=8)
d.t(s1_x + 12, s1_y + 24, "챌린지 대기", 13, INFO, KR, "start", 600)
d.t(s1_x + 12, s1_y + 44, "TTL 2분 · IP당 32", 12, MUTED, KR, "start")
d.t(s1_x + 12, s1_y + 62, "전체 256 한도", 12, MUTED, KR, "start")

# 상태 2: 등록 격리 (fail-closed)
s2_x, s2_y, s2_w, s2_h = 384, 160, 196, 72
d.box(s2_x, s2_y, s2_w, s2_h, fill=PAPER2, stroke=WARN, sw=1.2, r=8)
d.t(s2_x + 12, s2_y + 24, "등록 격리", 13, WARN, KR, "start", 600)
d.t(s2_x + 12, s2_y + 44, "fail-closed 차단", 12, MUTED, KR, "start")
d.t(s2_x + 12, s2_y + 62, "캐시 분리 대기", 12, MUTED, KR, "start")

# 상태 3: 라우팅 활성
s3_x, s3_y, s3_w, s3_h = 668, 160, 212, 72
d.box(s3_x, s3_y, s3_w, s3_h, fill=PAPER2, stroke=OK, sw=1.4, r=8)
d.t(s3_x + 12, s3_y + 24, "라우팅 활성", 13, OK, KR, "start", 600)
d.t(s3_x + 12, s3_y + 44, "admit → activate", 12, INK, MONO, "start")
d.t(s3_x + 12, s3_y + 62, "임대당 브리지 128", 12, MUTED, KR, "start")

# 상태 4: 취소·종료 전파
s4_x, s4_y, s4_w, s4_h = 668, 320, 212, 72
d.box(s4_x, s4_y, s4_w, s4_h, fill=PAPER2, stroke=BAD, sw=1.2, r=8)
d.t(s4_x + 12, s4_y + 24, "취소·종료 전파", 13, BAD, KR, "start", 600)
d.t(s4_x + 12, s4_y + 44, "revokeBridges", 12, INK, MONO, "start")
d.t(s4_x + 12, s4_y + 62, "leaseDone 닫힘", 12, MUTED, KR, "start")

# 상태 5: 정리 및 포트 유예
s5_x, s5_y, s5_w, s5_h = 384, 320, 196, 72
d.box(s5_x, s5_y, s5_w, s5_h, fill=PAPER2, stroke=RULE, sw=1.2, r=8)
d.t(s5_x + 12, s5_y + 24, "정리·포트 유예", 13, INK, KR, "start", 600)
d.t(s5_x + 12, s5_y + 44, "DNS 삭제·바인딩 만료", 12, MUTED, KR, "start")
d.t(s5_x + 12, s5_y + 62, "전용 포트 5분 유예", 12, MUTED, KR, "start")

# 종료 기호
ex, ey = 212, 356
d.o.append(f'<circle cx="{ex}" cy="{ey}" r="8" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
d.o.append(f'<circle cx="{ex}" cy="{ey}" r="5" fill="{MUTED}"/>')
d.t(ex, ey + 24, "종료", 12, MUTED, KR, "middle")

# 전이 화살표 (1~7)
d.arrow([(sx + 8, sy), (s1_x, sy)], c=INFO, m="info", sw=1.4)
d.t((sx + 8 + s1_x) // 2, sy - 10, "1 요청", 12, INFO, KR, "middle")

d.arrow([(s1_x + s1_w, sy), (s2_x, sy)], c=INFO, m="info", sw=1.4)
d.t((s1_x + s1_w + s2_x) // 2, sy - 10, "2 등록", 12, INFO, KR, "middle")

d.arrow([(s2_x + s2_w, sy), (s3_x, sy)], c=OK, m="ok", sw=1.6)
d.t((s2_x + s2_w + s3_x) // 2, sy - 10, "3 승인", 12, OK, KR, "middle")

# Focal: Renew 자기 고리 (스트림 보존)
d.arrow(
    [(s3_x + 48, s3_y), (s3_x + 48, s3_y - 32), (s3_x + 164, s3_y - 32), (s3_x + 164, s3_y)],
    c=ACC,
    m="acc",
    sw=1.6,
)
d.t(s3_x + 106, s3_y - 40, "4 Renew (스트림 유지)", 12, ACC, KR, "middle", 600)

# 활성 -> 취소·종료
d.arrow([(s3_x + 106, s3_y + s3_h), (s3_x + 106, s4_y)], c=BAD, m="bad", sw=1.4)
d.t(s3_x + 116, (s3_y + s3_h + s4_y) // 2 + 4, "5 해제·만료·차단·종료", 12, BAD, KR, "start")

# 격리 -> 정리 (미승인 만료)
d.arrow([(s2_x + 98, s2_y + s2_h), (s2_x + 98, s5_y)], c=WARN, m="warn", sw=1.4)
d.t(s2_x + 108, (s2_y + s2_h + s5_y) // 2 + 4, "미승인 만료", 12, WARN, KR, "start")

# 취소·종료 -> 정리
d.arrow([(s4_x, ey), (s5_x + s5_w, ey)], c=MUTED, m="ar", sw=1.4)
d.t((s4_x + s5_x + s5_w) // 2, ey - 10, "6 수거", 12, MUTED, KR, "middle")

# 정리 -> 종료
d.arrow([(s5_x, ey), (ex + 12, ey)], c=MUTED, m="ar", sw=1.4)
d.t((s5_x + ex + 12) // 2, ey - 10, "7 유예 만료(5분)", 12, MUTED, KR, "middle")

d.legend(456, [
    ("등록·대기", INFO),
    ("격리", WARN),
    ("활성", OK),
    ("취소·종료", BAD),
    ("갱신 유지 (Focal)", ACC),
])

out = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "01-02.lease-state.svg"))
d.save(out)
print(f"saved: {out}")
