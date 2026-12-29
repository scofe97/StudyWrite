#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 클라이언트 프로세스 신원(UID 0·UID 1000·보조 그룹 수)이 AUTH_SYS 숫자 전송(16그룹 상한·--manage-gids)과 NFSv4 idmap 속성 매핑(Y 숫자 직송 vs N 도메인 불일치 nobody 표시)을 거쳐, 단일 focal exports 스쿼시 결정(root_squash·유지·all_squash)과 로컬 POSIX·NFSv4 ACL 판정(허용 vs EACCES/EPERM)으로 갈리는 실제 값 흐름도.
"""NFS 신원 전달·idmap·스쿼시·권한 판정 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Flow13(D):
    """한글 13px 가독성과 Flowchart 도형 규약(Oval·Rect·Diamond·Merge Dot)을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def oval(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=20, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.1, r=20)
            tc = INK
        cx = x + w // 2
        if sub:
            self.t(cx, y + h // 2 - 4, title, 13, tc, KR if _has_kr(title) else MONO, "middle", 700)
            self.t(cx, y + h // 2 + 16, sub, 13 if _has_kr(sub) else 12, MUTED, KR if _has_kr(sub) else MONO, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13, tc, KR if _has_kr(title) else MONO, "middle", 700)

    def step(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.0, r=6)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            self.t(cx, y + h // 2 - 4, title, 13 if tf == KR else 12, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13 if tf == KR else 12, tc, tf, "middle", 600)

    def diamond(self, cx, cy, hw, hh, line1, line2=None, c=INFO, focal=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        if focal:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
            self.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
            tc = ACC
        else:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
            tc = INK
        if line2:
            self.t(cx, cy - 4, line1, 13, tc, KR, "middle", 700)
            self.t(cx, cy + 16, line2, 12 if not _has_kr(line2) else 13, MUTED if not focal else INK, KR if _has_kr(line2) else MONO, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, 13, tc, KR, "middle", 700)

    def dot(self, cx, cy, c=INK):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>')

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 740
assert W % 4 == 0 and H % 4 == 0

d = Flow13(
    W,
    H,
    "FLOWCHART · 02-01 §3",
    "AUTH_SYS · idmap · exports 스쿼시와 권한 판정",
    "클라이언트 프로세스의 UID 0·UID 1000과 보조 그룹이 AUTH_SYS 숫자 전송(16그룹 초과 시 --manage-gids)을 거치며, NFSv4 속성 표시(idmap Y 숫자 직송 대 N 도메인 불일치 nobody)와 분리되어 서버 exports 스쿼시 규칙(root_squash 65534 강등·유지·all_squash)과 로컬 POSIX·NFSv4 ACL 판정을 통해 허용 또는 EACCES·EPERM 으로 갈리는 흐름도.",
    lead="시작: 클라이언트 요청의 숫자 UID·GID가 스쿼시와 ACL 판정으로 흐르며, NFSv4 속성 표시와 갈립니다",
)

# ── 1. 대칭 좌표 상수 (모두 4의 배수) ──────────────────────────────────────
CX = 312             # 좌측 주 권한 판정 축 (Start · Step 1 · Focal D1 · Box 2b · Merge · D2)
ID_CX = 752          # 우측 NFSv4 idmap 속성 표시 축

# ── 2. 직각 화살표 (nodes 보다 먼저 그림) ──────────────────────────────────
# Start Oval (y=96..136) -> Step 1 (y=164..220)
d.arrow([(CX, 136), (CX, 162)], INFO, m="info", sw=1.5)
d.t(CX + 16, 154, "1", 11, INFO, MONO, "start", 700)

# Step 1 (x=136..488, mid y=192) -> 우측 idmap Diamond (ID_CX=752, cy=192, hw=144 -> left=608)
d.arrow([(488, 192), (606, 192)], WARN, m="warn", sw=1.4, dash="4 3")
d.t(548, 180, "1a 속성 교환", 13, WARN, KR, "middle", 600)

# D_ID (752, 192, hh=34 -> bot=226) -> 좌 OK (x=568..736, cx=652), 우 WARN (x=760..936, cx=848), y=276..332
d.arrow([(752, 226), (752, 248), (652, 248), (652, 274)], OK, m="ok", sw=1.4)
d.t(636, 266, "Y (기본)", 13, OK, KR, "end", 600)
d.arrow([(752, 226), (752, 248), (848, 248), (848, 274)], WARN, m="warn", sw=1.4)
d.t(864, 266, "N (idmap)", 13, WARN, KR, "start", 600)

# Step 1 (y=220) -> FOCAL D1 exports 스쿼시 (cx=312, cy=312, hw=148, hh=36 -> top=276, bot=348, L=164, R=460)
d.arrow([(CX, 220), (CX, 274)], ACC, m="acc", sw=1.6)
d.t(CX + 16, 252, "2 숫자 판정", 13, ACC, KR, "start", 600)

# FOCAL D1 -> 3개 스쿼시 상자 (y=396..452)
# Box 2a: x=24..200 (w=176, cx=112)
# Box 2b: x=224..400 (w=176, cx=312)
# Box 2c: x=424..600 (w=176, cx=512)
d.arrow([(164, 312), (112, 312), (112, 394)], WARN, m="warn", sw=1.5)
d.t(122, 376, "2a root_squash", 11, WARN, MONO, "start", 600)

d.arrow([(CX, 348), (CX, 394)], INFO, m="info", sw=1.5)
d.t(CX + 12, 376, "2b 유지", 13, INFO, KR, "start", 600)

d.arrow([(460, 312), (512, 312), (512, 394)], WARN, m="warn", sw=1.5)
d.t(524, 360, "2c all_squash", 11, WARN, MONO, "start", 600)

# 3개 스쿼시 상자 하단 (y=452) -> Merge Dot (cx=312, cy=484) -> D2 (cx=312, cy=544, hw=160, hh=34 -> top=510)
d.path("M 112 452 L 112 484 L 308 484", MUTED, 1.3)
d.path("M 512 452 L 512 484 L 316 484", MUTED, 1.3)
d.path("M 312 452 L 312 480", MUTED, 1.3)
d.arrow([(CX, 488), (CX, 508)], INFO, m="info", sw=1.5)
d.t(CX + 16, 502, "3", 11, INFO, MONO, "start", 700)

# D2 (312, 544, R=472, bot=578) -> 2개 종료 Oval
# 3a 허용 (우측): Oval x=612..936 (w=324, y=520..568)
d.arrow([(472, 544), (610, 544)], OK, m="ok", sw=1.6)
d.t(540, 532, "3a 일치 · 허용", 13, OK, KR, "middle", 600)

# 3b 거부 (하단): Oval x=144..480 (w=336, y=624..672)
d.arrow([(CX, 578), (CX, 622)], BAD, m="bad", sw=1.6)
d.t(CX + 16, 606, "3b 불일치 · DENY", 13, BAD, KR, "start", 600)

# ── 3. 도형 배치 (Oval · Rect · Diamond · Merge Dot) ───────────────────────
# Start Oval
d.oval(140, 96, 344, 40, "시작: 클라이언트 요청 (UID 0 · UID 1000)", c=INFO)

# Step 1: AUTH_SYS
d.step(136, 164, 352, 56, "AUTH_SYS 숫자 UID · GID 전송", "보조 그룹 ≤16 · 초과 시 --manage-gids", c=INFO)

# Right Side: NFSv4 idmap Diamond + 2 Result Rects
d.diamond(ID_CX, 192, 144, 34, "nfs4_disable_idmapping", "값은?", c=WARN)
d.step(568, 276, 168, 56, "숫자 \"1000\" 직송", "ls · chown 정상", c=OK, tinted=True)
d.step(760, 276, 176, 56, "불일치 시 nobody", "chown EINVAL 거부", c=WARN, tinted=True)

# Focal Diamond D1: exports 스쿼시 규칙
d.diamond(CX, 312, 148, 36, "exports 스쿼시 규칙?", "root · all · none", c=ACC, focal=True)

# 3 Squash Result Steps
d.step(24, 396, 176, 56, "UID 0 → 65534", "nobody 강등 (기본)", c=WARN, tinted=True)
d.step(224, 396, 176, 56, "UID 0 · 1000 유지", "일반 또는 no_root", c=INFO)
d.step(424, 396, 176, 56, "전체 → 익명 치환", "anonuid · anongid", c=WARN, tinted=True)

# Merge Dot (r=4)
d.dot(CX, 484, MUTED)

# Decision Diamond D2: 로컬 권한 · NFSv4 ACL
d.diamond(CX, 544, 160, 34, "로컬 POSIX · NFSv4 ACL", "ACE 순서 평가 통과?", c=INFO)

# End Ovals
d.oval(612, 520, 324, 48, "접근 허용 (읽기 · 쓰기)", "실제 인가는 숫자 UID 기준", c=OK, tinted=True)
d.oval(144, 624, 336, 48, "접근 거부 (EACCES · EPERM)", "권한 불일치 · root_squash 차단", c=BAD, tinted=True)

# ── 4. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 692
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("신원 전달 · 기본 판정", INFO),
        ("스쿼시 · idmap 주의", WARN),
        ("스쿼시 분기 (강조)", ACC),
        ("허용 · 정상", OK),
        ("거부 (EACCES · EPERM)", BAD),
    ],
)

out = d.save("02-01.squash-idmap-flow.svg")
print("saved:", out)
