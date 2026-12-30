#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""05-01 전체 요약 도식: CDN 계층(§1)·오리진 보호/엣지 인가(§2)·태그 Soft Purge(§3).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 984, 544
LEG_Y = 500
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 05-01 · CDN OVERVIEW",
    "CDN 계층·오리진 보호·Soft Purge 경로",
    "클라이언트 요청(비공개 콘텐츠는 Signed URL·Cookie 포함)이 Anycast Edge PoP 로 진입하면 "
    "엣지가 서명을 확인하고 동시 미스를 Request Collapsing 으로 묶어 Origin Shield 로 보냅니다. "
    "Origin Shield 는 mTLS(Authenticated Origin Pulls) 또는 OAC(SigV4)로 인증해 오리진을 호출하고, "
    "초기 미스(200)나 Soft Purge 뒤 재검증(304) 응답이 Shield 와 Edge 를 거쳐 클라이언트로 돌아갑니다. "
    "제어 평면에서는 배포·CMS 가 Purge API 를 호출해 Surrogate-Key 대상을 stale 로 전환하며, "
    "공인 IP 직접 우회 시도는 방화벽 드롭·mTLS 핸드셰이크 거부·S3 OAC HTTP 403 으로 각각 차단됩니다.",
    lead="§1 계층 캐시·병합, §2 오리진 보호·엣지 인가, §3 태그 Soft Purge 세 축의 전체 지도입니다.",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 12
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 20, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


def node(x, y, w, h, title, sub, stroke=RULE, fill=PAPER2, sw=1.1, title_c=INK):
    d.box(x, y, w, h, fill, stroke, sw)
    t_kr = is_kr(title)
    s_kr = is_kr(sub)
    d.t(x + w / 2, y + 24, title, 13 if t_kr else 12, title_c, KR if t_kr else MONO, "middle", 600)
    d.t(x + w / 2, y + 46, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO, "middle")


def alabel(x, y, txt, c=MUTED, anchor="middle", mask=False):
    sz = 13 if is_kr(txt) else 11
    if mask:
        w = round(text_w(txt, sz) + 8)
        lx = x - w / 2 if anchor == "middle" else (x - 4 if anchor == "start" else x - w + 4)
        d.o.append(f'<rect x="{lx}" y="{y - sz + 1}" width="{w}" height="{sz + 4}" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, anchor, 600)


# 1. Zones (z-order: bg -> zones -> arrows -> nodes)
# Zone 1: CLIENT / EXTERNAL (x=16..196, y=96..480)
# Zone 2: CDN HIERARCHY (x=268..716, y=96..224)
# Zone 3: ORIGIN BOUNDARY (x=788..968, y=96..480)
# Control plane container: CONTROL PLANE (x=268..716, y=276..384)
zone(16, 96, 176, 384, "CLIENT / EXTERNAL", MUTED)
zone(272, 96, 440, 132, "CDN HIERARCHY", MUTED)
zone(792, 96, 176, 384, "ORIGIN BOUNDARY", MUTED)
zone(272, 276, 440, 108, "CONTROL PLANE", MUTED)

# 2. Orthogonal connectors (strictly axis-aligned, rounded r=8 elbows, zero crossings)
# 1: Client -> Anycast Edge PoP (forward, y=156)
d.arrow([(184, 156), (284, 156)], INFO, "info", 1.5)
# 2: Anycast Edge PoP -> Origin Shield (forward, y=156)
d.arrow([(448, 156), (536, 156)], ACC, "acc", 1.6)
# 3: Origin Shield -> Origin (mTLS / OAC, y=156)
d.arrow([(700, 156), (800, 156)], OK, "ok", 1.6)

# 4: Response return path (Origin -> Shield -> Edge -> Client, y=188 dashed)
d.arrow([(800, 188), (700, 188)], OK, "ok", 1.4, dash="4 3")
d.arrow([(536, 188), (448, 188)], OK, "ok", 1.4, dash="4 3")
d.arrow([(284, 188), (184, 188)], OK, "ok", 1.4, dash="4 3")

# 5: Deploy/CMS -> Purge API (y=344)
d.arrow([(416, 344), (504, 344)], WARN, "warn", 1.5, dash="4 3")
# 5a: Purge API -> Anycast Edge PoP (rounded L-step through y=252 corridor)
d.path("M 536 316 V 260 Q 536 252 528 252 H 374 Q 366 252 366 244 V 204", WARN, 1.4, m="warn", dash="4 3")
# 5b: Purge API -> Origin Shield (straight vertical, x=618)
d.arrow([(618, 316), (618, 204)], WARN, "warn", 1.4, dash="4 3")

# Bypass scenario (non-sequential): Attacker -> Origin protection block (y=436)
d.arrow([(184, 436), (800, 436)], BAD, "bad", 1.5, dash="5 3")

# 3. Nodes
# Zone 1: Client (top) & Bypass Attacker (bottom)
node(28, 140, 156, 64, "시작: 클라이언트", "요청 · 서명(선택)", stroke=INFO, sw=1.2)

d.tone(28, 404, 156, 64, BAD, r=6, op="14", sw=1.2)
d.t(106, 428, "직접 우회 시도", 13, BAD, KR, "middle", 600)
d.t(106, 450, "공인 IP 직접 호출", 13, MUTED, KR, "middle")

# Zone 2: Anycast Edge PoP & Origin Shield (focal)
node(284, 140, 164, 64, "Anycast Edge PoP", "서명 · Collapsing", stroke=INFO, sw=1.2)

d.tone(536, 140, 164, 64, ACC, r=6, op="14", sw=1.6)
d.t(618, 164, "Origin Shield", 13, ACC, MONO, "middle", 600)
d.t(618, 186, "상단 캐시 · Collapsing", 13, MUTED, KR, "middle")

# Control plane: Deploy/CMS & Purge API
node(284, 316, 132, 56, "배포 · CMS", "API 호출 주체", stroke=WARN, sw=1.2)
node(504, 316, 156, 56, "Purge API", "Surrogate-Key · Tag", stroke=WARN, sw=1.2)

# Zone 3: Origin / S3 (top) & Origin protection block (bottom)
node(800, 140, 156, 64, "Origin · S3", "mTLS · OAC 검증", stroke=OK, sw=1.2)

d.tone(800, 404, 156, 64, BAD, r=6, op="14", sw=1.2)
d.t(878, 428, "오리진 보호 차단", 13, BAD, KR, "middle", 600)
d.t(878, 450, "드롭 · TLS 거부 · 403", 13, MUTED, KR, "middle")

# 4. Connector labels (open gaps, clear of borders and boxes)
alabel(232, 144, "1 요청", INFO, mask=True)
alabel(492, 144, "2 미스 통합", ACC)
alabel(752, 144, "3 mTLS·OAC", OK, mask=True)
alabel(752, 208, "4 200·304", OK, mask=True)
alabel(492, 208, "4 캐시 채움", OK)
alabel(232, 208, "4 응답 반환", OK, mask=True)
alabel(460, 332, "5 태그 호출", WARN)
alabel(452, 244, "5a Edge stale", WARN)
alabel(630, 256, "5b Shield stale", WARN, anchor="start")
alabel(492, 422, "우회 차단 · 방화벽 드롭 · mTLS 거부 · OAC 403", BAD)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("정상 진입", INFO),
        ("Origin Shield", ACC),
        ("인증 · 응답", OK),
        ("Soft Purge", WARN),
        ("우회 차단", BAD),
    ],
)

out_path = ASSETS / "05-01.chapter-overview.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
