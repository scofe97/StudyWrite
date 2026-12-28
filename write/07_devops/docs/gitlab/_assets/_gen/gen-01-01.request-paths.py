#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-swimlane
# 01-01 §3·§4 요청 종류(웹 UI·API / Git HTTPS / Git SSH)별 GitLab 처리 경로와 Puma 우회 지점
"""01-01 GitLab 요청 경로 비교 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-01-01.request-paths.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)과 범례 폭 정렬을 지키는 D 서브클래스."""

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


W = 980
LABEL_X0 = 12
LABEL_X1 = 164
LABEL_CX = 88

# 4개 아키텍처 단계 열 (4의 배수 정렬)
COLS = [
    (176, 152, "01 INGRESS"),
    (376, 152, "02 PROXY / SHELL"),
    (576, 192, "03 PUMA (RAILS)"),
    (808, 156, "04 DATA / GITALY"),
]

HDR_Y = 104
Y_L0 = 120
H_L0 = 228
Y_L1 = Y_L0 + H_L0  # 348
H_L1 = 152
Y_L2 = Y_L1 + H_L1  # 500
H_L2 = 200
Y_BOT = Y_L2 + H_L2  # 700

LEG_Y = Y_BOT + 20  # 720
H = LEG_Y + 52  # 772
BOX_H = 56
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(
    d,
    col_idx,
    y,
    title,
    sub,
    color,
    focal=False,
    title_kr=False,
    sub_kr=True,
    title_size=13,
    sub_size=13,
):
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{BOX_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, BOX_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, w, BOX_H, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (WARN if color == WARN else INK)
    d.t(cx, y + 23, title, title_size, t_col, t_fam, "middle", 600)
    d.t(cx, y + 43, sub, sub_size, MUTED, s_fam, "middle", 400)


d = D13(
    W,
    H,
    "GITLAB · REQUEST PATHS BY PROTOCOL",
    "요청 종류별 GitLab 처리 경로와 Puma 우회 지점",
    "웹 UI·API(A1~A3·A2b~A4b), Git HTTPS(B1~B4), Git SSH(C1~C4) 세 요청이 NGINX, Workhorse, sshd/gitlab-sshd, GitLab Shell, Puma, 객체 저장소, Gitaly 를 거치는 경로. 업로드는 Workhorse 가 Puma /authorize 인가(A2b) 후 저장소로 직접 올리고(A3b) Workhorse 가 완료를 통지(A4b)하며, SSH 내부 API 도 Workhorse 를 거쳐 Puma 에 권한을 확인(C2~C3)한다.",
    lead="시작: 웹·업로드(443), Git HTTPS(443), Git SSH(22) — 업로드와 Git 데이터는 Puma 를 우회합니다",
)

# 1. 배경 레인 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
LANES_BG = [
    (Y_L0, H_L0, True),
    (Y_L1, H_L1, False),
    (Y_L2, H_L2, True),
]
for yt, lh, tint in LANES_BG:
    if tint:
        d.o.append(f'<rect x="12" y="{yt}" width="{W - 28}" height="{lh}" fill="#F5F5F305"/>')
    d.line(12, yt, W - 16, yt, RULE, 1.0)
d.line(12, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 단계 헤더
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    d.t(cx, HDR_Y, label, 11, MUTED, MONO, "middle", 600)

# 3. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 72, "웹 UI · API", 13, INFO, KR, "middle", 700)
d.t(LABEL_CX, Y_L0 + 92, "TCP 443", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 112, "/users/sign_in", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 130, "/assets/*", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 148, "POST /uploads", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 52, "Git HTTPS", 13, OK, MONO, "middle", 700)
d.t(LABEL_CX, Y_L1 + 72, "TCP 443", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 92, "/info/refs", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 110, "/git-upload-pack", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L2 + 80, "Git SSH", 13, OK, MONO, "middle", 700)
d.t(LABEL_CX, Y_L2 + 100, "TCP 22", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L2 + 120, "ssh git@host", 11, MUTED, MONO, "middle")

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각 꺾임, 교차 0건)
x0, w0, cx0 = col_box(0)
x1, w1, cx1 = col_box(1)
x2, w2, cx2 = col_box(2)
x3, w3, cx3 = col_box(3)

# --- Lane 0 화살표 ---
y0_top = Y_L0 + 16  # 136
y0_mid = y0_top + BOX_H // 2  # 164
y0_a2b = y0_top + BOX_H + 36  # 228 (/authorize)
y0_a4b = y0_top + BOX_H + 72  # 264 (Workhorse -> Puma 완료 통지)
y0_off = Y_L0 + 148  # 268 (객체 저장소·디스크 상단)
y0_a3b = y0_off + BOX_H // 2  # 296 (객체 저장소·디스크 중앙)

d.arrow([(x0 + w0, y0_mid), (x1 - 2, y0_mid)], INFO, "info", 1.5)
d.t((x0 + w0 + x1) // 2, y0_mid - 12, "A1", 12, INFO, MONO, "middle", 700)

d.arrow([(x1 + w1, y0_mid), (x2 - 2, y0_mid)], INFO, "info", 1.5)
d.t((x1 + w1 + x2) // 2, y0_mid - 12, "A2", 12, INFO, MONO, "middle", 700)

d.arrow([(x2 + w2, y0_mid), (x3 - 2, y0_mid)], INFO, "info", 1.5)
d.t((x2 + w2 + x3) // 2, y0_mid - 12, "A3", 12, INFO, MONO, "middle", 700)

# A2b: Workhorse -> Puma (/authorize 선행 인가, WARN 점선)
d.arrow([(cx1 + 44, y0_top + BOX_H), (cx1 + 44, y0_a2b), (cx2 - 32, y0_a2b), (cx2 - 32, y0_top + BOX_H + 2)], WARN, "warn", 1.4, dash="4 3")
d.t((cx1 + 44 + cx2 - 32) // 2, y0_a2b - 10, "A2b /authorize", 11.5, WARN, MONO, "middle", 600)

# A4b: Workhorse -> Puma (업로드 완료 통지, INFO 점선 — 저장소 출발 아님)
d.arrow([(cx1 + 12, y0_top + BOX_H), (cx1 + 12, y0_a4b), (cx2 + 32, y0_a4b), (cx2 + 32, y0_top + BOX_H + 2)], INFO, "info", 1.4, dash="4 3")
d.t((cx1 + 12 + cx2 + 32) // 2, y0_a4b - 10, "A4b 완료 통지", 13, INFO, KR, "middle", 600)

# A3b: Workhorse -> 객체 저장소·디스크 (Puma 우회, focal ACC)
d.arrow([(cx1 - 28, y0_top + BOX_H), (cx1 - 28, y0_a3b), (x3 - 2, y0_a3b)], ACC, "acc", 1.6)
d.t(cx2 - 40, y0_a3b + 24, "A3b 정적 · 업로드 (Puma 우회)", 13, ACC, KR, "middle", 600)

# --- Lane 1 화살표 (Git HTTPS) ---
y1_top = Y_L1 + 16  # 364
y1_mid = y1_top + BOX_H // 2  # 392
y1_bus = Y_L1 + 124  # 472

d.arrow([(x0 + w0, y1_mid), (x1 - 2, y1_mid)], OK, "ok", 1.5)
d.t((x0 + w0 + x1) // 2, y1_mid - 12, "B1", 12, OK, MONO, "middle", 700)

# B2/B3: Workhorse <-> Puma 권한 확인 왕복
d.arrow([(x1 + w1, y1_mid - 12), (x2 - 2, y1_mid - 12)], WARN, "warn", 1.4, dash="4 3")
d.t((x1 + w1 + x2) // 2, y1_mid - 22, "B2", 12, WARN, MONO, "middle", 700)

d.arrow([(x2, y1_mid + 12), (x1 + w1 + 2, y1_mid + 12)], WARN, "warn", 1.4, dash="4 3")
d.t((x1 + w1 + x2) // 2, y1_mid + 30, "B3", 12, WARN, MONO, "middle", 700)

# B4: Workhorse -> Gitaly 직접 gRPC 스트리밍
d.arrow([(cx1, y1_top + BOX_H), (cx1, y1_bus), (cx3, y1_bus), (cx3, y1_top + BOX_H + 2)], OK, "ok", 1.6)
d.t(cx2, y1_bus - 14, "B4 gRPC 직접 스트리밍", 13, OK, KR, "middle", 600)

# --- Lane 2 화살표 (Git SSH — C2·C3 Workhorse 경유) ---
y2_top = Y_L2 + 16  # 516
y2_mid = y2_top + BOX_H // 2  # 544
y2_bot = Y_L2 + 124  # 624
y2_bot_mid = y2_bot + BOX_H // 2  # 652

d.arrow([(x0 + w0, y2_mid), (x1 - 2, y2_mid)], OK, "ok", 1.5)
d.t((x0 + w0 + x1) // 2, y2_mid - 12, "C1", 12, OK, MONO, "middle", 700)

# C4: GitLab Shell -> Gitaly 직접 gRPC 스트리밍 (상단 행 직행, 하단 Puma 와 비중첩)
d.arrow([(x1 + w1, y2_mid), (x3 - 2, y2_mid)], OK, "ok", 1.6)
d.t(cx2, y2_mid - 14, "C4 gRPC 직접 스트리밍", 13, OK, KR, "middle", 600)

# C2: GitLab Shell -> Workhorse -> Puma (권한 요청, WARN 점선)
d.arrow([(cx1 - 24, y2_top + BOX_H), (cx1 - 24, y2_bot - 2)], WARN, "warn", 1.4, dash="4 3")
d.t(cx1 - 36, (y2_top + BOX_H + y2_bot) // 2 + 4, "C2", 12, WARN, MONO, "end", 700)
d.arrow([(x1 + w1, y2_bot_mid - 12), (x2 - 2, y2_bot_mid - 12)], WARN, "warn", 1.4, dash="4 3")
d.t((x1 + w1 + x2) // 2, y2_bot_mid - 22, "C2", 12, WARN, MONO, "middle", 700)

# C3: Puma -> Workhorse -> GitLab Shell (권한 응답, WARN 점선)
d.arrow([(x2, y2_bot_mid + 12), (x1 + w1 + 2, y2_bot_mid + 12)], WARN, "warn", 1.4, dash="4 3")
d.t((x1 + w1 + x2) // 2, y2_bot_mid + 30, "C3", 12, WARN, MONO, "middle", 700)
d.arrow([(cx1 + 24, y2_bot), (cx1 + 24, y2_top + BOX_H + 2)], WARN, "warn", 1.4, dash="4 3")
d.t(cx1 + 36, (y2_top + BOX_H + y2_bot) // 2 + 4, "C3", 12, WARN, MONO, "start", 700)

# 5. 노드 카드 배치
# Lane 0
draw_node(d, 0, y0_top, "NGINX", ":443 TLS 종단", INFO)
draw_node(d, 1, y0_top, "Workhorse", "스마트 프록시", ACC, focal=True)
draw_node(d, 2, y0_top, "Puma (GitLab Rails)", "UI · API 본 처리", INFO, title_size=12)
draw_node(d, 3, y0_top, "PG · Redis · Gitaly", "메타 · 세션 · 코드", INFO, title_size=11.5)
draw_node(d, 3, y0_off, "객체 저장소 · 디스크", "public · 업로드", ACC, title_kr=True)

# Lane 1
draw_node(d, 0, y1_top, "NGINX", ":443 TLS 종단", OK)
draw_node(d, 1, y1_top, "Workhorse", "Smart HTTP", OK)
draw_node(d, 2, y1_top, "Puma (권한만)", "git_http_ok", WARN, title_kr=True, sub_kr=False, sub_size=11.5)
draw_node(d, 3, y1_top, "Gitaly", "SmartHTTPService", OK, sub_kr=False, sub_size=11.5)

# Lane 2
draw_node(d, 0, y2_top, "sshd / gitlab-sshd", ":22 / :2222", OK, title_size=11.5, sub_kr=False, sub_size=11.5)
draw_node(d, 1, y2_top, "GitLab Shell", "key-<id> 세션", OK, sub_size=13)
draw_node(d, 1, y2_bot, "Workhorse", "내부 API 중계", WARN)
draw_node(d, 2, y2_bot, "Puma (권한·훅)", "/api/v4/internal/allowed", WARN, title_kr=True, sub_kr=False, sub_size=11)
draw_node(d, 3, y2_top, "Gitaly", "SSHService", OK, sub_kr=False, sub_size=12)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("웹·API 처리", INFO),
        ("Workhorse→저장소 (Puma 우회)", ACC),
        ("권한·내부 API", WARN),
        ("Git→Gitaly 직접", OK),
    ],
)

out_path = ASSETS / "01-01.request-paths.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
