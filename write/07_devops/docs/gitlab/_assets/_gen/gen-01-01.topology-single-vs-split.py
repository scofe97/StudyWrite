#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture-delta
# 01-01 §7 단일 Omnibus 노드(1k)에서 2k TCP 분리·3k+ HA 분리·Helm 차트 토폴로지로의 구성·통신 변화
"""01-01 단일 노드 대비 HA 분리·Chart 토폴로지 변화 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-01-01.topology-single-vs-split.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


# 파라미터 격자 (4의 배수 정렬, transform 미사용)
W = 980
H = 688
LEG_Y = 636
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "ARCHITECTURE-DELTA · 01-01 §7 TOPOLOGY",
    "단일 노드에서 HA 분리·Helm 차트 토폴로지로의 구성 변화",
    "좌측 Before(1k 단일 Omnibus 노드: sshd·Shell(:22)가 권한 확인으로 NGINX·Workhorse(:443)로 가고, NGINX·WH 와 sshd·Shell 이 Git 데이터를 Gitaly 로 직접 보내며, NGINX·WH 는 웹·권한을 Puma(≥2)로 전달하고, Puma 는 Gitaly 와 PG·Redis 를 조회하며, Sidekiq(1)은 PG·Redis 에서 큐를 받아 Gitaly 를 갱신), 중앙 Changes(2k 분리부터 TCP 전환 8075·5432·6379, Web·Shell·Sidekiq 확장, 3k+ HA 의 LB·Consul·Praefect 2305·PgBouncer 6432·Patroni·Sentinel·객체 저장소 추가), 우측 After(3k+ HA 분리 및 Cloud Native Hybrid 에서 내부 TCP 포트 2305·3305·6432·6379 버스가 Gitaly·PostgreSQL·Redis 클러스터만 연결하고 S3 객체·Consul 은 선 밖 별도 카드로 배치) 3패널 비교도.",
    lead="2,000명 분리부터 Unix 소켓이 TCP 로 바뀌고, 3,000명+ HA 에서는 저장소 클러스터와 프록시가 붙습니다",
)

# 3패널 좌표: Before(좌) · Changes(중) · After(우)
PY = 100
PH = 516
BX, BW = 16, 260   # Before: 16..276
CX, CW = 292, 324  # Changes: 292..616
AX, AW = 632, 332  # After: 632..964

# 1. 3패널 외곽 프레임과 제목 띠 (모든 한글 13px 유지)
PANELS = [
    (BX, BW, "BEFORE · 1k", "8 vCPU · 16 GB", INFO, False),
    (CX, CW, "CHANGES · 2k→3k+", "2k TCP · 3k+ HA", ACC, False),
    (AX, AW, "AFTER · 3k+ HA", "VM · Helm Hybrid", OK, False),
]
for px, pw, title, sub, col, sub_kr in PANELS:
    d.box(px, PY, pw, PH, PAPER2, RULE, 1.0, r=8)
    d.tone(px + 8, PY + 8, pw - 16, 48, col, r=6, op="16", sw=1.1)
    d.t(px + pw // 2, PY + 28, title, 13, col if col != INFO else INK, KR, "middle", 700)
    d.t(px + pw // 2, PY + 48, sub, 13 if sub_kr else 11.5, MUTED, KR if sub_kr else MONO, "middle", 400)


# ── LEFT PANEL: BEFORE (1k 단일 노드 — 실제 호출 경로: WH·Shell→Gitaly 직접, Shell→WH→Puma, Redis→Sidekiq) ──
B_CX = BX + BW // 2  # 146

d.o.append(
    f'<rect x="{BX + 8}" y="{PY + 68}" width="{BW - 16}" height="{PH - 80}" '
    f'rx="6" fill="{PAPER}" stroke="{INFO}55" stroke-width="1" stroke-dasharray="4 3"/>'
)

# 2×3 격자 (내부 x=24..268, 좌우 8px 여백, 중앙 가로 틈 44px)
BW_COL = 92
BX_L = 32                 # 32..124 (cx=78)
BX_R = 168                # 168..260 (cx=214)
BCX_L = BX_L + BW_COL // 2  # 78
BCX_R = BX_R + BW_COL // 2  # 214

BH_ROW = 56
BY_R0 = 184  # 184..240 (mid=212) — NGINX·WH | sshd·Shell
BY_R1 = 324  # 324..380 (mid=352) — Puma(≥2) | Gitaly
BY_R2 = 464  # 464..520 (mid=492) — PG·Redis | Sidekiq(1)

# 화살표 (노드보다 먼저 그림, 전부 직각·교차 0)
# 1) sshd·Shell → NGINX·WH (권한, Workhorse 경유)
d.arrow([(BX_R, 216), (BX_L + BW_COL + 2, 216)], INFO, "info", 1.5)
d.t(B_CX, 204, "권한", 13, MUTED, KR, "middle", 500)

# 2) NGINX·WH → Puma(≥2) (웹·권한)
d.arrow([(60, BY_R0 + BH_ROW), (60, BY_R1 - 2)], INFO, "info", 1.5)
d.t(68, 306, "요청", 13, MUTED, KR, "start", 500)

# 3) NGINX·WH → Gitaly 직접 (Git HTTP, Puma 우회)
d.arrow([(108, BY_R0 + BH_ROW), (108, 280), (184, 280), (184, BY_R1 - 2)], OK, "ok", 1.5)
d.t(146, 270, "Git HTTP", 11, OK, MONO, "middle", 600)

# 4) sshd·Shell → Gitaly 직접 (Git SSH, Puma 우회)
d.arrow([(240, BY_R0 + BH_ROW), (240, BY_R1 - 2)], OK, "ok", 1.5)
d.t(232, 306, "SSH", 11, OK, MONO, "end", 600)

# 5) Puma(≥2) → Gitaly (Git 조회)
d.arrow([(BX_L + BW_COL, 356), (BX_R - 2, 356)], OK, "ok", 1.5)
d.t(B_CX, 344, "Git", 11, MUTED, MONO, "middle", 600)

# 6) Puma(≥2) → PG·Redis (SQL·세션·큐)
d.arrow([(BCX_L, BY_R1 + BH_ROW), (BCX_L, BY_R2 - 2)], OK, "ok", 1.5)
d.t(BCX_L + 8, 426, "SQL·큐", 13, MUTED, KR, "start", 500)

# 7) PG·Redis → Sidekiq(1) (큐 소비)
d.arrow([(BX_L + BW_COL, 496), (BX_R - 2, 496)], INFO, "info", 1.5)
d.t(B_CX, 484, "큐", 13, MUTED, KR, "middle", 500)

# 8) Sidekiq(1) → Gitaly (갱신)
d.arrow([(BCX_R, BY_R2), (BCX_R, BY_R1 + BH_ROW + 2)], OK, "ok", 1.5)
d.t(BCX_R - 8, 426, "갱신", 13, MUTED, KR, "end", 500)


def draw_before_box(x, y, w, h, title, sub, col, title_kr=False, sub_kr=True, t_size=11.5):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
    d.t(cx, y + 23, title, t_size, INK, KR if title_kr else MONO, "middle", 700)
    d.t(cx, y + 44, sub, 13 if sub_kr else 11.5, MUTED, KR if sub_kr else MONO, "middle", 400)


draw_before_box(BX_L, BY_R0, BW_COL, BH_ROW, "NGINX·WH", ":443 TLS", INFO, sub_kr=False)
draw_before_box(BX_R, BY_R0, BW_COL, BH_ROW, "sshd·Shell", ":22 SSH", INFO, sub_kr=False)
draw_before_box(BX_L, BY_R1, BW_COL, BH_ROW, "Puma(≥2)", "웹·권한", INFO)
draw_before_box(BX_R, BY_R1, BW_COL, BH_ROW, "Gitaly", "로컬 SSD", OK)
draw_before_box(BX_L, BY_R2, BW_COL, BH_ROW, "PG·Redis", "메타·세션·큐", OK)
draw_before_box(BX_R, BY_R2, BW_COL, BH_ROW, "Sidekiq(1)", "비동기", INFO)

d.t(B_CX, 558, "내부: Unix 소켓", 13, MUTED, KR, "middle", 500)
d.t(B_CX, 580, "단일 서버 (비-HA)", 13, MUTED, KR, "middle", 500)


# ── CENTER PANEL: CHANGES (변경 원장) ──────────────────────────────────────
LEDGER = [
    ("CHANGED", "내부 통신 (2k~)", "TCP 8075·5432·6379", ACC, True, False),
    ("MOVED", "Web·Shell·Sidekiq", "VM · Helm 확장", INFO, False, True),
    ("ADDED", "LB · Consul", "분산 · 탐색", OK, False, True),
    ("ADDED", "Praefect·Gitaly ×3", "Git HA :2305·3305", OK, False, False),
    ("ADDED", "Patroni·PgBouncer", "PG HA · :6432", OK, False, False),
    ("ADDED", "Sentinel·객체", "Redis HA · S3", WARN, False, False),
]
L_Y0 = PY + 72
L_STEP = 72
L_H = 60
for idx, (tag, target, diff, col, is_focal, diff_kr) in enumerate(LEDGER):
    ly = L_Y0 + idx * L_STEP
    lx = CX + 12
    lw = CW - 24  # 300
    d.o.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{L_H}" rx="6" fill="{PAPER}"/>')
    if is_focal:
        d.tone(lx, ly, lw, L_H, ACC, r=6, op="18", sw=1.5)
    else:
        d.tone(lx, ly, lw, L_H, col, r=6, op="10", sw=1.0)
    bx_tag = lx + 8
    by_tag = ly + 8
    d.tone(bx_tag, by_tag, 68, 20, col, r=4, op="24", sw=0.9)
    d.t(bx_tag + 34, by_tag + 14, tag, 11, col, MONO, "middle", 700)
    t_kr = any("가" <= ch <= "힣" for ch in target)
    d.t(bx_tag + 78, by_tag + 15, target, 13 if t_kr else 12, ACC if is_focal else INK, KR if t_kr else MONO, "start", 700)
    d.t(lx + 12, ly + 47, diff, 13 if diff_kr else 11.5, MUTED, KR if diff_kr else MONO, "start", 400)


# ── RIGHT PANEL: AFTER (3k+ HA / Chart 분리 — 내부 TCP 버스 연결 한정) ────
A_IN_X = AX + 12  # 644
A_IN_W = AW - 24  # 308
A_CX = AX + AW // 2  # 798

Y_LB = PY + 72      # 172
Y_APP = PY + 140    # 240
Y_TCP = PY + 212    # 312 (h=48 -> 360)
ST_X = A_IN_X + 32  # 676 (좌측 버스 x=652 에서 22px 가로 지선 확보)
ST_W = A_IN_W - 32  # 276
ST_CX = ST_X + ST_W // 2  # 814
BUS_X = A_IN_X + 8  # 652
ST_H = 48
ST_YS = [PY + 276, PY + 332, PY + 388, PY + 452]  # 376, 432, 488, 552 (하단 600 <= 616)

W_WEB = 160
W_SK = 136
X_WEB = A_IN_X
X_SK = A_IN_X + W_WEB + 12
CX_WEB = X_WEB + W_WEB // 2
CX_SK = X_SK + W_SK // 2

# 화살표 (노드보다 먼저 그림, 전부 직각, 내부 TCP 버스는 Gitaly·PG·Redis 만 연결)
d.arrow([(CX_WEB, Y_LB + 44), (CX_WEB, Y_APP - 2)], OK, "ok", 1.5)
d.arrow([(CX_WEB, Y_APP + 56), (CX_WEB, Y_TCP - 2)], ACC, "acc", 1.5)
d.arrow([(CX_SK, Y_APP + 56), (CX_SK, Y_TCP - 2)], ACC, "acc", 1.5)

# 내부 TCP 포트 띠 하단에서 내려가는 수직 버스 + Gitaly·PG·Redis 3개 클러스터만 직각 분기
d.line(BUS_X, Y_TCP + 48, BUS_X, ST_YS[2] + ST_H // 2, ACC, 1.5)
for sy in ST_YS[:3]:
    my = sy + ST_H // 2
    d.arrow([(BUS_X, my), (ST_X - 2, my)], ACC, "acc", 1.5)

# 1) 외부 LB
d.o.append(f'<rect x="{A_IN_X}" y="{Y_LB}" width="{A_IN_W}" height="44" rx="6" fill="{PAPER}"/>')
d.tone(A_IN_X, Y_LB, A_IN_W, 44, OK, r=6, op="14", sw=1.1)
d.t(A_CX, Y_LB + 19, "+ 외부 LB", 13, OK, KR, "middle", 700)
d.t(A_CX, Y_LB + 37, "TCP 443 · 22", 11.5, MUTED, MONO, "middle", 400)

# 2) Web·Shell ×3 & Sidekiq ×2
d.o.append(f'<rect x="{X_WEB}" y="{Y_APP}" width="{W_WEB}" height="56" rx="6" fill="{PAPER}"/>')
d.tone(X_WEB, Y_APP, W_WEB, 56, INFO, r=6, op="14", sw=1.1)
d.t(CX_WEB, Y_APP + 23, "Web·Shell ×3", 12.5, INK, MONO, "middle", 700)
d.t(CX_WEB, Y_APP + 43, "VM / Helm", 11.5, MUTED, MONO, "middle", 400)

d.o.append(f'<rect x="{X_SK}" y="{Y_APP}" width="{W_SK}" height="56" rx="6" fill="{PAPER}"/>')
d.tone(X_SK, Y_APP, W_SK, 56, INFO, r=6, op="14", sw=1.1)
d.t(CX_SK, Y_APP + 23, "Sidekiq ×2", 13, INK, MONO, "middle", 700)
d.t(CX_SK, Y_APP + 43, "VM / Helm", 11.5, MUTED, MONO, "middle", 400)

# 3) Focal 내부 TCP 포트 띠 (HA 포트 명시)
d.o.append(f'<rect x="{A_IN_X}" y="{Y_TCP}" width="{A_IN_W}" height="48" rx="6" fill="{PAPER}"/>')
d.tone(A_IN_X, Y_TCP, A_IN_W, 48, ACC, r=6, op="1C", sw=1.6)
d.t(A_CX, Y_TCP + 19, "내부 TCP 포트", 13, ACC, KR, "middle", 700)
d.t(A_CX, Y_TCP + 39, "2305·3305 · 6432 · 6379", 11.5, ACC, MONO, "middle", 700)

# 4) 상태 저장 HA 계층 (앞 3카드만 버스에 연결, S3·Consul 은 선 밖 별도 카드)
ST_CARDS = [
    ("+ Gitaly ×3·Praefect", ":2305 / TLS :3305", OK, False, False),
    ("+ PG ×3·Patroni·PgBouncer", "HA · 풀링 :6432", OK, False, True),
    ("+ Redis·Sentinel", "세션·큐 :6379", OK, False, True),
    ("+ S3 객체 · Consul", "업로드 · 탐색", WARN, True, True),
]
for idx, (sy, (title, sub, col, t_kr, s_kr)) in enumerate(zip(ST_YS, ST_CARDS)):
    bx, bw = (ST_X, ST_W) if idx < 3 else (A_IN_X, A_IN_W)
    bcx = bx + bw // 2
    d.o.append(f'<rect x="{bx}" y="{sy}" width="{bw}" height="{ST_H}" rx="6" fill="{PAPER}"/>')
    d.tone(bx, sy, bw, ST_H, col, r=6, op="12", sw=1.1)
    d.t(bcx, sy + 19, title, 13 if t_kr else 11.5, col, KR if t_kr else MONO, "middle", 700)
    d.t(bcx, sy + 39, sub, 13 if s_kr else 11.5, MUTED, KR if s_kr else MONO, "middle", 400)

# 2. 범례
d.legend(
    LEG_Y,
    [
        ("기존 · 수평 이동 (MOVED)", INFO),
        ("TCP 전환 경계 (CHANGED)", ACC),
        ("HA 클러스터 추가 (ADDED)", OK),
        ("외부 객체 저장소 분리", WARN),
    ],
)

out_path = ASSETS / "01-01.topology-single-vs-split.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
