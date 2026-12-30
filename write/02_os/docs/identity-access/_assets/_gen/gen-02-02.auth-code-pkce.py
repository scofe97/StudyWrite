#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 6749(§4.1 Authorization Code), RFC 7636(§4.1~§4.6 PKCE S256), RFC 9700(§2.1.1, §4.7.1), OpenID Connect Core 1.0 Errata Set 2(§3.1.2~§3.1.3.7)
# 타입 스펙: type-sequence
"""Authorization Code + PKCE(S256) 인가 흐름과 state·nonce·code_verifier 검증 및 불일치 거부 시퀀스.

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

W, H = 960, 920
LANE_W = 176
Y0 = 96
H_BOX = 48
LX = {"ua": 116, "rp": 364, "idp": 624, "api": 856}

FX, FY, FW, FH = 264, 560, 444, 212
DIV_Y = 684
RAIL_BOT = 852
LEG_Y = 868

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "SEQUENCE · AUTHORIZATION CODE + PKCE (S256)",
    "Authorization Code + PKCE 흐름과 공격 방어선",
    "User-Agent, RP Client, IdP/Auth Server, Resource API 네 주체 사이에서 "
    "code_challenge(S256)·state·nonce·code_verifier가 단계별로 이동하며 "
    "로그인 CSRF, 인가 코드 가로채기, ID Token 재전송을 막는 흐름이다. "
    "토큰 교환 구간은 ALT 분기로 S256 검증 통과 시 토큰 발급과 RP 로컬 iss·aud·nonce 검증, "
    "verifier 불일치 시 400 invalid_grant 차단을 대조한다.",
    lead="PKCE S256 은 코드 가로채기를, state 는 로그인 CSRF 를, nonce 는 ID Token 재전송을 각 검증 지점에서 차단합니다",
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

# Divider inside ALT
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 2. Lifelines (dashed vertical)
for x in LX.values():
    d.line(x, Y0 + H_BOX + 4, x, RAIL_BOT, RULE, 1.0, "3 5")


def guard(x, y, txt, c):
    sz = 13 if is_kr(txt) else 11
    lw = round(text_w(txt, sz) + 12)
    d.o.append(f'<rect x="{x - 4}" y="{y - 13}" width="{lw}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, "start", 600)


guard(FX + 56, FY + 16, "[S256 일치]", OK)
guard(FX + 12, DIV_Y + 20, "[verifier 불일치]", BAD)

# 3. Actor boxes
actors = [
    ("ua", "User-Agent", "브라우저"),
    ("rp", "RP Client", "웹 앱 서버"),
    ("idp", "IdP / Auth", "인가 · 토큰 서버"),
    ("api", "Resource API", "자원 서버"),
]
for key, title, sub in actors:
    x = LX[key]
    d.box(x - LANE_W // 2, Y0, LANE_W, H_BOX, PAPER2, RULE, 1.0)
    d.t(x, Y0 + 20, title, 12, INK, MONO, "middle", 600)
    d.t(x, Y0 + 39, sub, 13, MUTED, KR, "middle")


# 4. Activation bars — disjoint from lane_chip y intervals
def act(key, y1, y2):
    x = LX[key]
    d.o.append(
        f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


act("rp", 168, 196)
act("rp", 248, 280)
act("idp", 316, 396)
act("rp", 424, 452)
act("rp", 508, 548)
act("idp", 516, 548)
act("idp", 596, 628)
act("rp", 596, 628)
act("idp", 720, 756)
act("rp", 720, 756)
act("rp", 800, 832)
act("api", 800, 832)


# 5. Message arrows (strictly one arrow per y-row)
def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + 6 * dr
    ax2 = x2 - 6 * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = lx if lx is not None else (x1 + x2) / 2
    sz = 13 if is_kr(label) else 11
    lw = round(text_w(label, sz) + 12)
    d.o.append(f'<rect x="{mx - lw / 2}" y="{y - 23}" width="{lw}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(mx, y - 9, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        sw = round(text_w(sub, ssz) + 12)
        d.o.append(f'<rect x="{mx - sw / 2}" y="{y + 5}" width="{sw}" height="18" rx="2" fill="{PAPER}"/>')
        d.t(mx, y + 18, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def lane_chip(key, y, txt, c, w=176):
    x = LX[key]
    h = 26
    d.o.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    d.tone(x - w // 2, y - h // 2, w, h, c, r=4, op="18", sw=1.1)
    sz = 13 if is_kr(txt) else 11
    d.t(x, y + 5, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


# --- Flow steps ---
msg("ua", "rp", "1 시작: 로그인", 180, INFO, "info")
lane_chip("rp", 224, "verifier·state·nonce", INFO, w=176)
msg("rp", "ua", "2 302 /authorize (S256)", 268, INFO, "info", dash="4 3", sub="code_challenge·state·nonce")
# Crosses RP lifeline: anchor label in gap between RP(364) and IdP(624) -> x=494
msg("ua", "idp", "3 로그인·동의", 328, INFO, "info", sub="code_challenge·state·nonce", lx=494)
msg("idp", "ua", "4 302 callback", 384, INFO, "info", dash="4 3", sub="code·state", lx=494)
msg("ua", "rp", "5 callback", 436, INFO, "info", sub="code·state")
lane_chip("rp", 480, "state 대조", OK, w=124)
msg("rp", "idp", "6 POST /token", 528, ACC, "acc", sub="code·code_verifier + secret 등")

# --- ALT Region 1: valid PKCE ---
msg("idp", "rp", "7 ID·Access·Refresh", 612, OK, "ok", dash="4 3")
lane_chip("rp", 652, "iss·aud·nonce 검증", OK, w=172)

# --- ALT Region 2: mismatched verifier ---
msg("idp", "rp", "7b 400 invalid_grant", 736, BAD, "bad", dash="4 3")

# --- Resource API call (crosses IdP lifeline: anchor label in gap between IdP(624) and API(856) -> x=740) ---
msg("rp", "api", "8 Bearer API 호출", 812, INFO, "info", sub="Access Token", lx=740)

# 6. Legend (all 4 colors used in body: INFO, OK, ACC, BAD)
d.legend(
    LEG_Y,
    [
        ("인가·API 경로", INFO),
        ("PKCE 검증 교환 (Focal)", ACC),
        ("검증 통과·발급", OK),
        ("코드 가로채기 차단", BAD),
    ],
)

out = ASSETS / "02-02.auth-code-pkce.svg"
d.save(str(out))
print(f"wrote {out.name}")
