#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 7519(JWT §4.1.7 jti), RFC 9449(DPoP §8·§11.1 Nonce·jti Replay 방어), RFC 8725(JWT BCP §3.8·§3.9)
# 타입 스펙: type-sequence
"""2단계 챌린지-응답(일회용 Nonce 발급·개인키 서명·1회 소비·단명 Capability 토큰 발급)과 가로챈 서명 재전송(Replay) 거부 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 688
LANE_W = 200
Y0 = 96
H_BOX = 48
LX = {"client": 168, "server": 480, "attacker": 792}
FX, FY, FW, FH = 44, 160, 872, 452
DIV_Y = 456
RAIL_BOT = 624
LEG_Y = 640

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "SEQUENCE · CHALLENGE NONCE & REPLAY DEFENSE",
    "2단계 챌린지·Nonce 1회 소비와 Replay 차단",
    "위 구간은 클라이언트가 챌린지를 요청해 서버로부터 일회용 nonce=7f3a(TTL 60s)를 받고, "
    "개인키로 도메인·목적·nonce에 서명해 제출하면 서버가 서명 검증 직후 nonce를 1회 소비(삭제)하고 "
    "단명 Capability 토큰(aud·jti·TTL 5m)을 발급하는 정상 흐름이다. 아래 구간은 공격자가 가로챈 "
    "동일 서명을 재전송했을 때 이미 소비된 nonce로 판정해 401 Replay 거부를 반환하는 흐름이다.",
    lead="서버가 발급한 일회용 nonce 를 검증 직후 즉시 소비하므로, 가로챈 서명을 재전송해도 401 로 차단됩니다",
)

# 1. Combined fragment (ALT) — z-order: behind lifelines, activations, arrows
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{RULE}" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Divider between normal flow and replay attempt
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 2. Lifelines (dashed vertical)
for x in LX.values():
    d.line(x, Y0 + H_BOX + 4, x, RAIL_BOT, RULE, 1.0, "3 5")


def guard(x, y, txt, c):
    sz = 13 if is_kr(txt) else 11
    lw = round(text_w(txt, sz) + 12)
    d.o.append(f'<rect x="{x - 4}" y="{y - 13}" width="{lw}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, "start", 600)


guard(FX + 56, FY + 16, "[정상 챌린지]", OK)
guard(FX + 12, DIV_Y + 20, "[서명 재전송]", BAD)

# 3. Actor boxes
actors = [
    ("client", "클라이언트", "개인키 보유"),
    ("server", "인증 서버", "Nonce · 토큰 발급"),
    ("attacker", "공격자", "서명 가로채기"),
]
for key, title, sub in actors:
    x = LX[key]
    d.box(x - LANE_W // 2, Y0, LANE_W, H_BOX, PAPER2, RULE, 1.0)
    d.t(x, Y0 + 20, title, 13, INK, KR, "middle", 600)
    d.t(x, Y0 + 39, sub, 13, MUTED, KR, "middle")


# 4. Activation bars — strictly disjoint from lane_chip y intervals
def act(key, y1, y2):
    x = LX[key]
    d.o.append(
        f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


# Region 1 activations (chips at client y=300 [287..313], server y=380 [367..393])
act("server", 204, 260)
act("client", 252, 276)
act("client", 324, 348)
act("server", 332, 356)
act("server", 404, 432)

# Region 2 activations (chip at server y=548 [535..561])
act("server", 496, 524)
act("server", 572, 600)


# 5. Message arrows (strictly one arrow per y-row, never opposing on same y)
def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + 8 * dr
    ax2 = x2 - 10 * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    sz = 13 if is_kr(label) else 11
    lw = round(text_w(label, sz) + 12)
    d.o.append(f'<rect x="{mx - lw / 2}" y="{y - 23}" width="{lw}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(mx, y - 9, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        sw = round(text_w(sub, ssz) + 12)
        d.o.append(f'<rect x="{mx - sw / 2}" y="{y + 5}" width="{sw}" height="18" rx="2" fill="{PAPER}"/>')
        d.t(mx, y + 18, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def lane_chip(key, y, txt, c, w=164):
    x = LX[key]
    h = 26
    d.o.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    d.tone(x - w // 2, y - h // 2, w, h, c, r=4, op="18", sw=1.1)
    sz = 13 if is_kr(txt) else 11
    d.t(x, y + 5, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


# --- Region 1: normal 2-step challenge ---
msg("client", "server", "1 시작: 챌린지 요청", 212, INFO, "info")
msg("server", "client", "2 nonce=7f3a", 256, INFO, "info", dash="4 3", sub="TTL 60s")
lane_chip("client", 300, "개인키 서명", INFO, w=124)
msg("client", "server", "3 서명 제출", 340, INFO, "info", sub="nonce=7f3a")
lane_chip("server", 380, "검증 · nonce 소비", OK, w=156)
msg("server", "client", "4 단명 토큰 발급", 424, ACC, "acc", sub="aud · jti · 5m")

# --- Region 2: replay attempt ---
msg("attacker", "server", "5 서명 재전송", 504, WARN, "warn", sub="nonce=7f3a")
lane_chip("server", 548, "nonce 미존재", BAD, w=132)
msg("server", "attacker", "6 401 Replay 거부", 592, BAD, "bad", dash="4 3")

# 6. Legend (all 5 colors used in body)
d.legend(
    LEG_Y,
    [
        ("챌린지·서명", INFO),
        ("1회 소비 통과", OK),
        ("토큰 발급 (Focal)", ACC),
        ("재전송 시도", WARN),
        ("401 Replay 차단", BAD),
    ],
)

out = ASSETS / "02-01.challenge-nonce-replay.svg"
d.save(str(out))
print(f"wrote {out.name}")
