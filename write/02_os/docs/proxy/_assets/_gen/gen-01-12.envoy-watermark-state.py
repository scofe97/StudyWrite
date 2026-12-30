#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""Envoy 1.40.0 연결별 수위(watermark) 기반 배압 상태 머신.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, ACC, OK, BAD, KR, MONO

W, H = 960, 420
LEG_Y = 368
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "PROXY · 01-12 · ENVOY WATERMARK STATE",
    "Envoy 연결별 수위 기반 배압 상태 전이",
    "Envoy 1.40.0 에서 버퍼가 high_watermark(기본 1 MiB)를 넘으면 정상 읽기에서 배압 활성 상태로 전환해 "
    "업스트림 읽기와 HTTP/2 윈도를 정지하고, low_watermark(512 KiB) 아래로 비워지면 정상 읽기로 복귀한다. "
    "per_connection_buffer_high_watermark_timeout 설정 시에만 초과 후 연결을 종료한다.",
    lead="시작: 버퍼가 높은 선(1 MiB)을 넘으면 읽기를 멈추고 낮은 선(512 KiB) 아래에서 재개합니다.",
)

# 상태 좌표 (전부 4의 배수, 수평 1열 직각 전이)
S1_X, S1_Y, S1_W, S1_H = 104, 164, 212, 92
S2_X, S2_Y, S2_W, S2_H = 400, 164, 224, 92
S3_X, S3_Y, S3_W, S3_H = 716, 164, 176, 92
CY = S1_Y + S1_H // 2  # 210

# 1. Start dot -> S1
d.o.append(f'<circle cx="56" cy="{CY}" r="6" fill="{INK}"/>')
d.arrow([(62, CY), (S1_X, CY)], INK, "ar", 1.4)

# 2. 직각 전이 경로 (z-order: 노드보다 먼저 그림)
# 1 (ACC): S1 -> S2 (상단 ㄷ자)
s1_cx = S1_X + S1_W // 2  # 210
s2_cx = S2_X + S2_W // 2  # 512
d.arrow([(s1_cx, S1_Y), (s1_cx, 124), (s2_cx, 124), (s2_cx, S2_Y)], ACC, "acc", 1.8)

# 2 (OK): S2 -> S1 (하단 ㄷ자)
d.arrow([(s2_cx, S2_Y + S2_H), (s2_cx, 304), (s1_cx, 304), (s1_cx, S1_Y + S1_H)], OK, "ok", 1.5)

# 3 (BAD, dashed): S2 -> S3
d.arrow([(S2_X + S2_W, CY), (S3_X, CY)], BAD, "bad", 1.5, "4 3")

# S3 -> End ringed dot
d.arrow([(S3_X + S3_W, CY), (916, CY)], BAD, "bad", 1.4)
d.o.append(f'<circle cx="924" cy="{CY}" r="8" fill="none" stroke="{INK}" stroke-width="1.4"/>')
d.o.append(f'<circle cx="924" cy="{CY}" r="5" fill="{INK}"/>')

# 3. 상태 상자 (rx=8)
states = [
    (S1_X, S1_Y, S1_W, S1_H, OK, False, "정상 읽기", "high 미돌파", "읽기 · H2 윈도 열림"),
    (S2_X, S2_Y, S2_W, S2_H, ACC, True, "배압 활성", "low 하회 전 유지", "읽기 · H2 윈도 중단"),
    (S3_X, S3_Y, S3_W, S3_H, BAD, False, "연결 종료", "timeout 초과 시", "미지정·0 은 미발생"),
]
for x, y, w, h, col, focal, title, l1, l2 in states:
    cx = x + w // 2
    d.tone(x, y, w, h, col, r=8, op="22" if focal else "14", sw=1.8 if focal else 1.2)
    d.t(cx, y + 28, title, 14, col, KR, "middle", 600)
    d.t(cx, y + 54, l1, 13, INK if focal else MUTED, KR, "middle")
    d.t(cx, y + 76, l2, 13, MUTED, KR, "middle")

# 4. 전이 라벨
mid12 = (s1_cx + s2_cx) // 2
d.t(mid12, 112, "1 버퍼 > 1 MiB (high_watermark)", 13, ACC, KR, "middle", 600)
d.t(mid12, 326, "2 버퍼 < 512 KiB (low = high/2)", 13, OK, KR, "middle", 600)
mid23 = (S2_X + S2_W + S3_X) // 2
d.t(mid23, CY - 12, "3 timeout", 11, BAD, MONO, "middle", 600)
d.t(mid23, CY + 20, "초과", 13, BAD, KR, "middle", 600)

# 5. 범례 (본문 3색 전부 선언)
d.legend(
    LEG_Y,
    [
        ("정상 읽기", OK),
        ("배압 정지(Focal)", ACC),
        ("timeout 종료", BAD),
    ],
)

out_path = ASSETS / "01-12.envoy-watermark-state.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
