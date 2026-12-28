# 02-02.conntrack-states — 엔트리 하나가 생겨서 사라지기까지 · 상태 축과 플래그 축은 따로다
# 2026-12-28 R2 수정(F7·F8):
#   - ctstate ESTABLISHED(SYN-ACK 시점)와 TCP 내부 상태·타임아웃(SYN_SENT 120초 → SYN_RECV 60초 →
#     3번째 ACK 뒤 TCP ESTABLISHED 432000초·[ASSURED])을 어긋나지 않게 분리 표기
#   - kube-proxy 노드 기본 오버라이드 86400초(24h) 병기
#   - early_drop 구간 라벨을 비-ASSURED 우선 축출로 정정
# 타입 스펙: type-state — 상태는 rx=8 둥근 사각, 시작은 채운 점, 끝은 고리 점.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 760
d = D(W, H, "CONNTRACK ENTRY · CTSTATE vs TCP INTERNAL & FLAGS",
      "conntrack 엔트리가 생겨서 사라지기까지 — 플래그는 상태와 다른 축이다",
      "위 축은 ctstate 전이(NEW → ESTABLISHED), 아래 축은 플래그와 TCP 내부 상태·타임아웃이다. "
      "SYN-ACK 관측 시 ctstate는 ESTABLISHED로 바뀌고 [UNREPLIED]가 떨어지지만 TCP 내부 상태는 SYN_RECV(60초)다. "
      "3번째 ACK 뒤 TCP 내부 상태가 ESTABLISHED에 도달하며 [ASSURED]와 432000초(kube-proxy 기본 86400초)가 적용된다.",
      lead="ctstate ESTABLISHED(SYN-ACK)와 TCP ESTABLISHED·[ASSURED](3번째 ACK)는 시점이 다르다")

CY, BH = 324, 96                    # 상태 축 276 .. 372
DOT_X, END_X = 44, 896
NEW_CX, NEW_W = 248, 188            # 154 .. 342
EST_CX, EST_W = 684, 280            # 544 .. 824
SIDE_Y, SIDE_H = 128, 72            # 주 경로 밖 상태 레인 128 .. 200 (상태 상자와 76px 간격)
RAIL_Y = 460                        # 플래그·TCP 내부 상태 축


def state(cx, w, name, desc, ttl, c):
    x, y = cx - w // 2, CY - BH // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{BH}" rx="8" '
               f'fill="{c}12" stroke="{c}" stroke-width="1.4"/>')
    d.t(cx, CY - 24, ddx.fit(name, 13, w - 20, name), 13, c, MONO, "middle", 600)
    d.t(cx, CY + 2, ddx.fit(desc, 13, w - 20, desc), 13, INK, KR)
    d.t(cx, CY + 28, ddx.fit(ttl, 12, w - 16, ttl), 12, MUTED, MONO)


def side(cx, w, name, desc, c):
    d.o.append(f'<rect x="{cx-w//2}" y="{SIDE_Y}" width="{w}" height="{SIDE_H}" rx="8" '
               f'fill="{c}12" stroke="{c}" stroke-width="1.1"/>')
    d.t(cx, SIDE_Y + 28, ddx.fit(name, 13, w - 18, name), 13, c, MONO, "middle", 600)
    d.t(cx, SIDE_Y + 52, ddx.fit(desc, 12, w - 14, desc), 12, INK, KR)


# ── 상태 축 — 생성 → ctstate NEW → ctstate ESTABLISHED → 소멸 ────────
d.o.append(f'<circle cx="{DOT_X}" cy="{CY}" r="6" fill="{INK}"/>')
d.path(f"M {DOT_X+8} {CY} L {NEW_CX-NEW_W//2-8} {CY}", MUTED, 1.5, m="ar")
d.t(96, CY - 30, "첫 패킷", 12, MUTED, KR)
d.t(96, CY - 12, "TCP SYN", 12, SOFT, MONO)

state(NEW_CX, NEW_W, "NEW", "응답 대기 (ctstate)", "TCP SYN_SENT 120초", WARN)

d.path(f"M {NEW_CX+NEW_W//2} {CY} L {EST_CX-EST_W//2-8} {CY}", MUTED, 1.5, m="ar")
d.t(424, CY - 26, "반대 방향 패킷", 12, MUTED, KR)
d.t(424, CY - 10, "SYN-ACK", 12, SOFT, MONO)

state(EST_CX, EST_W, "ESTABLISHED", "양방향 관측 (ctstate)", "SYN_RECV 60초 → ACK 뒤 432000초", OK)

d.path(f"M {EST_CX+EST_W//2} {CY} L {END_X-14} {CY}", MUTED, 1.5, m="ar")
d.t(860, CY - 28, "수명 만료", 12, MUTED, KR)
d.t(860, CY - 10, "정상 삭제", 12, SOFT, KR)

d.o.append(f'<circle cx="{END_X}" cy="{CY}" r="8" fill="none" stroke="{MUTED}" stroke-width="1.4"/>')
d.o.append(f'<circle cx="{END_X}" cy="{CY}" r="5" fill="{MUTED}"/>')

# ── 주 경로 밖 상태 셋 (위 레인 · 화살표 길이 모두 ≥68px) ──────────────
side(172, 224, "UNTRACKED", "엔트리 미생성", MUTED)
d.path(f"M 140 {CY} L 140 {SIDE_Y+SIDE_H+8}", MUTED, 1.4, m="ar")
d.o.append(f'<circle cx="140" cy="{CY}" r="3" fill="{MUTED}"/>')
d.t(152, 248, "raw NOTRACK", 12, MUTED, KR, "start")

side(444, 248, "INVALID", "무효 판정(규칙 폐기)", BAD)
d.path(f"M 516 {CY} L 516 {SIDE_Y+SIDE_H+8}", BAD, 1.4, m="bad", dash="5 4")
d.o.append(f'<circle cx="516" cy="{CY}" r="3" fill="{BAD}"/>')
d.t(528, 248, "어느 상태에서든", 12, BAD, KR, "start")

side(732, 256, "RELATED", "부모 연결의 보조 연결", INFO)
d.path(f"M 732 {CY-BH//2} L 732 {SIDE_Y+SIDE_H+8}", INFO, 1.4, m="info")
d.t(744, 248, "헬퍼가 인지", 12, INFO, KR, "start")

# ── 플래그·TCP 내부 상태 축 — 세 사건이 서로 다른 자리에 온다 ─────────
E1, E2, E3 = 220, 456, 728
d.t(24, 432, "플래그 · TCP 내부 상태 축", 12, SOFT, KR, "start")
d.line(108, RAIL_Y, 856, RAIL_Y, RULE, 1.0)
d.t(868, RAIL_Y + 4, "시간", 12, SOFT, KR, "start")

# 두 번째와 세 번째 사이의 간격 — focal 1곳
d.line(E2, RAIL_Y, E3, RAIL_Y, ACC, 2.6)
d.t((E2 + E3) // 2, RAIL_Y - 14, "SYN_RECV(60초) 간격", 12, ACC, KR, "middle", 600)

for x, y0, flag, when, tcp_note, c in (
    (E1, CY + BH // 2, "[UNREPLIED] 부착", "첫 패킷 (SYN)", "TCP SYN_SENT · 120초", MUTED),
    (E2, CY, "[UNREPLIED] 탈락", "SYN-ACK · ctstate 전환", "TCP SYN_RECV · 60초", MUTED),
    (E3, CY + BH // 2, "[ASSURED] 부착", "3번째 ACK · TCP ESTABLISHED", "커널 432000초 · kube-proxy 86400초", ACC),
):
    d.line(x, y0, x, RAIL_Y - 6, c, 1.0, "4 4")
    d.o.append(f'<circle cx="{x}" cy="{RAIL_Y}" r="4.5" fill="{c}"/>')
    d.t(x, RAIL_Y + 24, flag, 12, c, MONO, "middle", 600)
    d.t(x, RAIL_Y + 44, when, 12, c if c is ACC else SOFT, KR)
    d.t(x, RAIL_Y + 64, tcp_note, 12, INK if c is ACC else MUTED, MONO if c is MUTED else KR)

# ── 두 번째 소멸 경로 — [ASSURED] 이전 전체 구간 괄호(early_drop) ────
BR_X0, BR_X1, BR_Y0, BR_Y1 = E1, E3 - 16, 548, 564
BR_MID = (BR_X0 + BR_X1) // 2
d.path(f"M {BR_X0} {BR_Y0} L {BR_X0} {BR_Y1} L {BR_X1} {BR_Y1} L {BR_X1} {BR_Y0}", BAD, 1.4)
d.path(f"M {BR_MID} {BR_Y1} L {BR_MID} 620 L {END_X} 620 L {END_X} {CY+16}", BAD, 1.5, m="bad")
d.t(636, 644, "테이블 포화 · 비-ASSURED 구간 우선 축출 (early_drop)", 12, BAD, KR, "middle", 600)

d.legend(700, [("응답 대기", WARN), ("ctstate 수립", OK), ("무효 · 우선 축출", BAD),
               ("보조 연결", INFO), ("[ASSURED] · TCP 확정", ACC)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.conntrack-states.svg"))
print("ok 02-02.conntrack-states")
