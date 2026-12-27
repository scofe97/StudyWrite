#!/usr/bin/env python3
# 사실 출처: AWS Transit Gateway(how-transit-gateways-work, tgw-route-tables), AWS Direct Connect(WorkingWithVirtualInterfaces), AWS PrivateLink(what-is-privatelink, create-endpoint-service)
# 타입 스펙: type-architecture
"""온프레미스·Direct Connect·Transit Gateway 격리 구조와 중복 CIDR 간 PrivateLink 단방향 경로."""
import importlib.util
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
if not os.path.exists(os.path.join(ASSETS, "dd.py")):
    _p = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    if _p.exists():
        _spec = importlib.util.spec_from_file_location("dd", _p)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        sys.modules["dd"] = _mod

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 40


W, H = 992, 568
LEG_Y = 524
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = Canvas(
    W,
    H,
    "AWS MULTI-VPC · HYBRID & PRIVATELINK TOPOLOGY",
    "Transit Gateway 격리와 PrivateLink 단방향 경로",
    "상단에서 온프레미스 192.168.0.0/16의 사내→VPC 요청이 1a 주 경로 Direct Connect Transit VIF 또는 1b 백업 Site-to-Site VPN으로 진입해 2a BGP·2b 백업을 거쳐 Transit Gateway의 RT-OnPrem에 도달한다. RT-OnPrem이 3a로 VPC-A 10.10.0.0/16에, 3b로 VPC-B 10.20.0.0/16에 전달하고, 회신은 RT-Prod와 RT-Dev가 맡아 교차 비전파로 Prod와 Dev 간 통신을 차단한다. 하단에서는 동일 CIDR 10.10.0.0/16을 쓰는 Consumer VPC의 서비스 호출이 4 ENI 호출로 Interface Endpoint 서브넷 ENI에 닿고, 5 L4 단방향으로 Endpoint Service Provider NLB에 매핑(역방향 차단)된 뒤 6 전달로 Provider VPC 10.10.0.0/16 백엔드 대상에 도달한다.",
    lead="허브 라우트 테이블은 비중복 Spoke 를 격리하고, PrivateLink 는 중복 CIDR 간 L4 단방향 연결을 엽니다",
)

# ── 1. Zones (drawn first) ──────────────────────────────────────────────────
d.zone(16, 112, 136, 228, "ON-PREMISES", size=12, c=MUTED)
d.zone(416, 112, 560, 228, "AWS REGION · TRANSIT GATEWAY", size=12, c=MUTED)
d.zone(16, 364, 960, 144, "AWS PRIVATELINK · CIDR 중복 허용 단방향", size=13, c=MUTED)

# ── 2. Orthogonal Connectors (drawn before boxes for clean z-order) ─────────
# 1a: On-Prem (x=144) <-> Direct Connect (x=224), top row y=188/196
d.arrow([(144, 204), (160, 204), (160, 188), (222, 188)], OK, "ok")
d.arrow([(224, 196), (168, 196), (168, 212), (146, 212)], OK, "ok")
d.t(196, 174, "1a 주", 13, OK, KR, weight=600)

# 1b: On-Prem (x=144) <-> Site-to-Site VPN (x=224), bot row y=284/292 (dashed backup)
d.arrow([(144, 256), (168, 256), (168, 284), (222, 284)], WARN, "warn", dash="4 3")
d.arrow([(224, 292), (160, 292), (160, 264), (146, 264)], WARN, "warn", dash="4 3")
d.t(196, 270, "1b 백업", 13, WARN, KR, weight=600)

# 2a: Direct Connect (356) <-> TGW (428)
d.arrow([(356, 188), (426, 188)], OK, "ok")
d.arrow([(428, 196), (358, 196)], OK, "ok")
d.t(392, 174, "2a BGP", 12, OK, MONO, weight=600)

# 2b: VPN (356) <-> TGW (428)
d.arrow([(356, 284), (426, 284)], WARN, "warn", dash="4 3")
d.arrow([(428, 292), (358, 292)], WARN, "warn", dash="4 3")
d.t(392, 270, "2b 백업", 13, WARN, KR, weight=600)

# 3a: TGW (704) <-> VPC-A Prod (808) — inbound via RT-OnPrem, return via RT-Prod
d.arrow([(704, 188), (806, 188)], OK, "ok")
d.arrow([(808, 196), (706, 196)], OK, "ok")
d.t(756, 174, "3a RT-OnPrem", 11, OK, MONO, weight=600)
d.t(756, 214, "회신 RT-Prod", 13, MUTED, KR)

# 3b: TGW (704) <-> VPC-B Dev (808) — inbound via RT-OnPrem, return via RT-Dev
d.arrow([(704, 284), (806, 284)], INFO, "info")
d.arrow([(808, 292), (706, 292)], INFO, "info")
d.t(756, 270, "3b RT-OnPrem", 11, INFO, MONO, weight=600)
d.t(756, 310, "회신 RT-Dev", 13, MUTED, KR)

# Lower Band: PrivateLink unidirectional arrows (y=452)
d.arrow([(196, 452), (282, 452)], OK, "ok")
d.t(240, 438, "4 ENI 호출", 13, OK, KR, weight=600)

d.arrow([(468, 452), (586, 452)], OK, "ok")
d.t(528, 438, "5 L4 단방향", 13, OK, KR, weight=600)
d.t(528, 476, "역방향 차단", 13, BAD, KR, weight=600)

d.arrow([(744, 452), (814, 452)], OK, "ok")
d.t(780, 438, "6 전달", 13, OK, KR, weight=600)

# ── 3. Upper Band Nodes ─────────────────────────────────────────────────────
# Start Trigger (Upper)
d.t(84, 156, "시작: 사내→VPC", 13, INFO, KR, weight=600)

# On-Premises
d.tone(24, 184, 120, 96, INFO, r=6, op="10", sw=1.0)
d.t(84, 212, "데이터센터", 13, INK, KR, weight=600)
d.t(84, 234, "192.168.0.0/16", 12, INFO, MONO, weight=600)
d.t(84, 258, "BGP 피어", 13, MUTED, KR)

# Direct Connect (Primary)
d.tone(224, 164, 132, 56, OK, r=6, op="12", sw=1.1)
d.t(290, 186, "Direct Connect", 12, OK, MONO, weight=600)
d.t(290, 206, "Transit VIF (주)", 13, MUTED, KR)

# Site-to-Site VPN (Backup)
d.tone(224, 260, 132, 56, WARN, r=6, op="12", sw=1.0)
d.t(290, 282, "Site-to-Site VPN", 11, WARN, MONO, weight=600)
d.t(290, 302, "IPsec (백업)", 13, MUTED, KR)

# Transit Gateway (Focal 1)
d.tone(428, 136, 276, 188, ACC, r=8, op="12", sw=1.4)
d.t(566, 156, "Transit Gateway", 13, ACC, MONO, weight=600)

# Inner Route Tables inside TGW (Left: RT-OnPrem for DXGW·VPN ingress, Right: RT-Prod & RT-Dev isolated)
d.tone(440, 168, 116, 144, INFO, r=4, op="12", sw=1.0)
d.t(498, 222, "RT-OnPrem", 12, INFO, MONO, weight=600)
d.t(498, 242, "DXGW·VPN", 11, MUTED, MONO)
d.t(498, 262, "10.10 · 10.20", 11, MUTED, MONO)

d.tone(568, 168, 124, 48, OK, r=4, op="14", sw=1.0)
d.t(630, 188, "RT-Prod", 12, OK, MONO, weight=600)
d.t(630, 206, "10.10 · 192.168", 11, MUTED, MONO)

d.tone(568, 264, 124, 48, INFO, r=4, op="14", sw=1.0)
d.t(630, 284, "RT-Dev", 12, INFO, MONO, weight=600)
d.t(630, 302, "10.20 · 192.168", 11, MUTED, MONO)

# Isolation marker between RT-Prod and RT-Dev inside TGW (gap y=216..264)
d.t(630, 244, "교차 비전파", 13, BAD, KR, weight=600)

# Spoke VPC-A (Prod)
d.box(808, 164, 156, 56, PAPER2, OK, sw=1.1, r=6)
d.t(886, 186, "VPC-A (Prod)", 13, INK, MONO, weight=600)
d.t(886, 206, "10.10.0.0/16", 12, OK, MONO)

# Spoke VPC-B (Dev)
d.box(808, 260, 156, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(886, 282, "VPC-B (Dev)", 13, INK, MONO, weight=600)
d.t(886, 302, "10.20.0.0/16", 12, INFO, MONO)

# Isolation label between VPC-A (bottom 220) and VPC-B (top 260)
d.t(886, 244, "Prod ↔ Dev 차단", 13, BAD, KR, weight=600)

# ── 4. Lower Band Nodes (PrivateLink) ───────────────────────────────────────
# Start Trigger (Lower)
d.t(114, 398, "시작: 서비스 호출", 13, WARN, KR, weight=600)

# Consumer VPC (overlapping CIDR)
d.tone(32, 416, 164, 72, WARN, r=6, op="10", sw=1.1)
d.t(114, 438, "Consumer VPC", 12, INK, MONO, weight=600)
d.t(114, 458, "10.10.0.0/16", 12, WARN, MONO, weight=600)
d.t(114, 478, "CIDR 중복", 13, WARN, KR)

# Interface Endpoint ENI
d.tone(284, 416, 184, 72, INFO, r=6, op="12", sw=1.1)
d.t(376, 438, "Interface Endpoint", 12, INFO, MONO, weight=600)
d.t(376, 458, "서브넷 ENI", 13, INK, KR)
d.t(376, 478, "Private DNS", 11, MUTED, MONO)

# Endpoint Service (Provider NLB)
d.tone(588, 416, 156, 72, OK, r=6, op="12", sw=1.1)
d.t(666, 438, "Endpoint Service", 12, OK, MONO, weight=600)
d.t(666, 458, "Provider NLB", 12, INK, MONO)
d.t(666, 478, "L4 TCP·UDP", 11, MUTED, MONO)

# Provider VPC (same CIDR)
d.tone(816, 416, 144, 72, WARN, r=6, op="10", sw=1.1)
d.t(888, 438, "Provider VPC", 12, INK, MONO, weight=600)
d.t(888, 458, "10.10.0.0/16", 12, WARN, MONO, weight=600)
d.t(888, 478, "백엔드 대상", 13, MUTED, KR)

# ── 5. Legend ───────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("허브 핵심(TGW)", ACC),
        ("주 경로·허용", OK),
        ("백업·CIDR 중복", WARN),
        ("격리·역방향 차단", BAD),
        ("경계·인터페이스", INFO),
    ],
)

out = os.path.join(ASSETS, "02-01.vpc-topology.svg")
d.save(out)
print("wrote", out)
