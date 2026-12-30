#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 6749(§1.4~§1.5), RFC 7662(§2.1~§2.2 Introspection), RFC 9068(§2.2), RFC 9700(§4.14 Refresh Token), OpenID Connect Core 1.0 Errata Set 2(§2, §3.1.3.7)
# 타입 스펙: type-architecture
"""IdP·RP·Resource API 신뢰 경계에서 ID·Access·Refresh Token 3종의 발행·보관·검증(aud) 경로와 금지 경로.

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

W, H = 992, 648
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "ARCHITECTURE · OIDC & OAUTH 2.0 TOKEN BOUNDARIES",
    "세 토큰의 신뢰 경계와 검증 주체",
    "IdP·인가 서버, RP·클라이언트, Resource API 세 신뢰 경계에서 ID Token·Access Token·Refresh Token이 "
    "어디로 발급·전달되고 누가 검증하는지 보인다. ID Token은 RP가 iss·aud=client_id·exp·iat(조건부 nonce·azp)로 검증하고 API로 보내지 않는다. "
    "Access Token은 RP가 파싱 없이 전달하고 Resource API가 aud=api·exp·scope(요청 시)와 JWKS 또는 RFC 7662 Introspection으로 검증한다. "
    "Refresh Token은 /token에서 RP 서버(BFF)로 초기 발급된 뒤 IdP 회전 저장소와 갱신·응답을 주고받는다.",
    lead="ID Token 은 RP 로그인 검증용, Access Token 은 Resource API 인가용, Refresh Token 은 IdP 갱신용으로 경계를 나눕니다",
)

# ── 1. Zones (drawn first: bg -> zones -> arrows -> nodes) ──────────────────
# Gap 1: 264..332 (68px), Gap 2: 616..684 (68px)
d.zone(16, 108, 248, 464, "IdP · 인가 서버", size=13, c=MUTED)
d.zone(332, 108, 284, 368, "RP · 클라이언트", size=13, c=MUTED)
d.zone(684, 108, 292, 368, "Resource API", size=13, c=MUTED)

# ── 2. Orthogonal Connectors (drawn before nodes for clean z-order) ─────────
# 1. IdP /token -> RP ID Token 검증 (horizontal y=184)
d.arrow([(248, 184), (344, 184)], OK, "ok")
d.t(298, 174, "1 ID", 11, OK, MONO, weight=600)

# X. Forbidden: RP ID Token -> Resource API (dashed BAD, horizontal y=184)
d.arrow([(600, 184), (696, 184)], BAD, "bad", dash="5 3")
d.t(650, 174, "X 금지", 13, BAD, KR, weight=600)

# 2. IdP /token -> RP Access Token 전달 (straight horizontal y=268)
d.arrow([(248, 268), (344, 268)], INFO, "info")
d.t(298, 258, "2 Access", 11, INFO, MONO, weight=600)

# 3. RP Access Token 전달 -> Resource API 검증 (horizontal y=280)
d.arrow([(600, 280), (696, 280)], INFO, "info")
d.t(650, 270, "3 Bearer", 11, INFO, MONO, weight=600)

# 4a. Initial Refresh issuance: IdP /token -> RP Refresh 보관 (BFF)
d.path("M 248 304 H 272 Q 280 304 280 312 V 376 Q 280 384 288 384 H 344", WARN, 1.5, m="warn")
d.t(314, 374, "4a RT", 11, WARN, MONO, weight=600)

# 4b. RP Refresh 보관 -> IdP Refresh 저장소 (rotation request)
d.arrow([(348, 412), (252, 412)], WARN, "warn")
d.t(298, 402, "4b 회전", 13, WARN, KR, weight=600)

# 4c. IdP Refresh 저장소 -> RP Refresh 보관 (rotated RT·AT response)
d.arrow([(248, 444), (344, 444)], WARN, "warn", dash="4 3")
d.t(298, 434, "4c 응답", 13, WARN, KR, weight=600)

# Internal vertical link inside Resource API: Access 검증(y=316) -> 키·상태 조회(y=364)
d.arrow([(830, 316), (830, 364)], MUTED, "ar", dash="4 3")

# 5. Resource API 키·상태 조회 -> IdP JWKS·Introspect (clean corridor y=524 below Zone 2 & 3)
d.path("M 830 452 V 516 Q 830 524 822 524 H 252", MUTED, 1.5, m="ar", dash="4 3")
d.t(540, 512, "5 JWKS · RFC 7662", 11, MUTED, MONO, weight=600)

# ── 3. Zone 1 Nodes: IdP · 인가 서버 ────────────────────────────────────────
# Box 1a: Token Endpoint (y=144..316) — neutral hub (distinct from INFO blue)
d.box(32, 144, 216, 172, PAPER2, MUTED, sw=1.1, r=6)
d.t(140, 172, "토큰 발급 (/token)", 13, INK, KR, weight=600)
d.t(140, 198, "시작: 인가 코드 교환", 13, MUTED, KR)
d.t(140, 226, "ID · Access · Refresh", 11, MUTED, MONO)
d.t(140, 254, "서명 kid(JWT) · exp 부여", 13, MUTED, KR)
d.t(140, 284, "aud 대상별 분리", 13, OK, KR, weight=600)

# Box 1b: Refresh Family Store (y=364..456)
d.tone(32, 364, 216, 92, WARN, r=6, op="12", sw=1.1)
d.t(140, 398, "Refresh 저장소", 13, WARN, KR, weight=600)
d.t(140, 426, "재사용 탐지 · 패밀리 폐기", 13, MUTED, KR)

# Box 1c: JWKS / Introspection (y=488..556) — neutral infrastructure
d.box(32, 488, 216, 68, PAPER2, RULE, sw=1.0, r=6)
d.t(140, 514, "JWKS · Introspect", 12, INK, MONO, weight=600)
d.t(140, 538, "공개키 · active 응답", 13, MUTED, KR)

# ── 4. Zone 2 Nodes: RP · 클라이언트 ────────────────────────────────────────
# Box 2a: ID Token Verifier — FOCAL (ACC, single focal point)
d.tone(348, 144, 252, 84, ACC, r=8, op="12", sw=1.4)
d.t(474, 168, "ID Token 검증기 (RP)", 13, ACC, KR, weight=600)
d.t(474, 190, "iss · aud=client_id · exp · iat", 11, INK, MONO)
d.t(474, 212, "요청 시 nonce · 확장 시 azp", 13, MUTED, KR)

# Box 2b: Access Token Forwarder (INFO blue)
d.tone(348, 244, 252, 72, INFO, r=6, op="10", sw=1.1)
d.t(474, 270, "Access Token 전달기", 13, INFO, KR, weight=600)
d.t(474, 296, "파싱 금지 · 로그인 금지", 13, BAD, KR)

# Box 2c: Refresh Token Vault (BFF) (WARN amber)
d.tone(348, 364, 252, 92, WARN, r=6, op="10", sw=1.1)
d.t(474, 398, "Refresh 보관 (BFF)", 13, WARN, KR, weight=600)
d.t(474, 426, "서버 저장 · 브라우저 비노출", 13, MUTED, KR)

# ── 5. Zone 3 Nodes: Resource API ───────────────────────────────────────────
# Box 3a: Forbidden ID Token Drop
d.o.append(
    f'<rect x="700" y="144" width="260" height="84" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.1" stroke-dasharray="5 3"/>'
)
d.t(830, 174, "ID Token 수신 거부", 13, BAD, KR, weight=600)
d.t(830, 202, "aud 불일치 · API 인가 불가", 13, MUTED, KR)

# Box 3b: Access Token Verifier
d.tone(700, 244, 260, 72, OK, r=6, op="12", sw=1.1)
d.t(830, 270, "Access Token 검증기", 13, OK, KR, weight=600)
d.t(830, 296, "aud=api · exp · scope(요청 시)", 13, INK, KR)

# Box 3c: Verification Lookup — neutral infrastructure
d.box(700, 364, 260, 92, PAPER2, RULE, sw=1.0, r=6)
d.t(830, 398, "로컬 JWKS · Introspect", 13, INK, KR, weight=600)
d.t(830, 426, "저지연 대 즉시 폐기 절충", 13, MUTED, KR)

# ── 6. Legend (all 5 colors used in body) ───────────────────────────────────
d.legend(
    600,
    [
        ("ID 검증 (Focal)", ACC),
        ("정상 발급·인가", OK),
        ("Access 전달", INFO),
        ("Refresh 발급·회전", WARN),
        ("금지 경로·차단", BAD),
    ],
)

out = ASSETS / "02-02.token-boundaries.svg"
d.save(str(out))
print(f"wrote {out.name}")
