#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Kubernetes API 버전 변환, Deprecated 감지(Warning 299·메트릭·Audit) 및 etcd 단일 Storage Version 구조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 980, 540
LEG_Y = 488
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_legend(d, y, items):
    d.line(16, y, d.w - 16, y, RULE, 0.8)
    d.t(16, y + 24, "LEGEND", 10, SOFT, MONO, "start", 600)
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 23, lab, 12, MUTED, KR, "start")
        x += 40 + sum(13 if '가' <= ch <= '힣' else 8 for ch in lab)


def zone_rect(d, x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}" fill-opacity="0.02" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 3"/>'
    )
    d.t(x + 12, y + 20, label, 12, MUTED, MONO, "start", 600)


d = D(
    W,
    H,
    "ARCHITECTURE · KUBERNETES API VERSIONING & STORAGE",
    "API 버전 변환과 Deprecated 감지·단일 저장 구조",
    "구버전(v1beta1)과 신버전(v1) 클라이언트 요청이 kube-apiserver로 들어옵니다. "
    "구버전 요청은 Deprecated 필터·훅을 거쳐 apiserver_requested_deprecated_apis 메트릭과 "
    "k8s.io/deprecated Audit 어노테이션을 기록합니다. "
    "두 요청은 모두 Internal Hub 변환기에서 무손실 Round-trip 변환을 거쳐 etcd에 v1 형식으로 새로 직렬화되며, "
    "조회 시 역변환 응답이 클라이언트로 돌아올 때 구버전 경로에만 Warning: 299 응답 헤더가 붙습니다.",
    lead="구버전(A)·신버전(B)은 Hub 변환 후 etcd를 공유하고, Warning: 299는 본 처리 응답 반환 시 붙습니다",
)

# 1. 실행 경계 존 (3개, z-order: 존 → 화살표 → 노드)
zone_rect(d, 16, 96, 164, 372, "CLIENTS")
zone_rect(d, 288, 96, 444, 372, "KUBE-APISERVER")
zone_rect(d, 816, 240, 148, 228, "ETCD STORAGE")

# 시작 요청 표지
d.t(98, 140, "시작: 객체 읽기·쓰기", 13, INFO, KR, "middle", 600)

# 좌표 상수 (모두 4의 배수)
C1 = (28, 160, 140, 80)   # 구버전 클라이언트 (x=28..168)
C2 = (28, 344, 140, 80)   # 신버전 클라이언트 (x=28..168)
A1 = (304, 160, 128, 80)  # Deprecated 필터·훅 (x=304..432)
A3 = (504, 136, 216, 84)  # 관측·감사 기록 (x=504..720) — 정식 메트릭명 2줄
A2 = (508, 276, 192, 148) # Internal Hub 변환기 (단일 Focal, x=508..700)
E1 = (828, 276, 124, 148) # etcd 저장소 (x=828..952)

# 2. 직각 화살표 (노드보다 먼저 그려 z-order 유지, 교차 0건)
# A1: C1 -> A1 (구버전 요청)
d.arrow([(C1[0] + C1[2], 184), (A1[0], 184)], WARN, "warn", 1.5)
d.t(236, 172, "A1 v1beta1 요청", 12, WARN, KR, "middle", 600)

# A4: A1 -> C1 (본 처리 후 Warning: 299 포함 응답 반환)
d.arrow([(A1[0], 220), (C1[0] + C1[2], 220)], WARN, "warn", 1.3, dash="4 3")
d.t(236, 240, "A4 Warning: 299", 11, WARN, MONO, "middle", 600)

# A2: A1 -> A3 (메트릭·Audit 계측, 길이 72px)
d.arrow([(A1[0] + A1[2], 180), (A3[0], 180)], INFO, "info", 1.3, dash="4 3")
d.t(468, 168, "A2 계측", 12, INFO, KR, "middle", 600)

# A3: A1 -> A2 (내부 Hub로 전달, 바깥쪽 직각 L-경로)
d.arrow([(344, A1[1] + A1[3]), (344, 300), (A2[0], 300)], WARN, "warn", 1.5)
d.t(428, 288, "A3 Hub 변환", 12, WARN, KR, "middle", 600)

# A4 내부 반환: A2 -> A1 (본 처리 응답이 필터를 거쳐 돌아감, 안쪽 직각 L-경로)
d.arrow([(A2[0], 328), (392, 328), (392, A1[1] + A1[3])], WARN, "warn", 1.3, dash="4 3")
d.t(450, 346, "A4 응답 반환", 12, WARN, KR, "middle", 600)

# B1: C2 -> A2 (신버전 GA 요청, 경고 없음) — KUBE-APISERVER 존 내부에 라벨 배치
d.arrow([(C2[0] + C2[2], 372), (A2[0], 372)], OK, "ok", 1.5)
d.t(400, 362, "B1 v1 요청 (경고 없음)", 12, OK, KR, "middle", 600)

# B2: A2 -> C2 (신버전 응답 반환, 경고 없음) — KUBE-APISERVER 존 내부에 라벨 배치
d.arrow([(A2[0], 404), (C2[0] + C2[2], 404)], OK, "ok", 1.3, dash="4 3")
d.t(400, 422, "B2 응답 (경고 없음)", 12, OK, KR, "middle", 600)

# S1: A2 -> E1 (신규 쓰기 직렬화, Focal)
d.arrow([(A2[0] + A2[2], 320), (E1[0], 320)], ACC, "acc", 1.7)
d.t(772, 308, "S1 쓰기", 12, ACC, KR, "middle", 600)

# S2: E1 -> A2 (조회 후 요청 버전 역변환)
d.arrow([(E1[0], 380), (A2[0] + A2[2], 380)], MUTED, "ar", 1.3, dash="4 3")
d.t(772, 398, "S2 역변환", 12, MUTED, KR, "middle", 600)

# 3. 노드 상자 (단일 Focal = Internal Hub 변환기, 관측=INFO / etcd=중립 MUTED 분리)
# C1: 구버전 클라이언트
x, y, w, h = C1
d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.2)
d.t(x + w // 2, y + 32, "구버전 클라이언트", 13, WARN, KR, "middle", 600)
d.t(x + w // 2, y + 56, "v1beta1 (Deprecated)", 11, MUTED, MONO, "middle")

# C2: 신버전 클라이언트
x, y, w, h = C2
d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
d.t(x + w // 2, y + 32, "신버전 클라이언트", 13, OK, KR, "middle", 600)
d.t(x + w // 2, y + 56, "v1 (GA 권장)", 12, MUTED, KR, "middle")

# A1: Deprecated 필터·훅
x, y, w, h = A1
d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.2)
d.t(x + w // 2, y + 32, "Deprecated 필터", 13, WARN, KR, "middle", 600)
d.t(x + w // 2, y + 56, "계측 · 응답 헤더", 12, MUTED, KR, "middle")

# A3: 관측·감사 기록 (INFO 전용)
x, y, w, h = A3
d.box(x, y, w, h, fill=PAPER2, stroke=INFO, sw=1.2, r=6)
d.t(x + w // 2, y + 24, "관측 · 감사 기록", 13, INFO, KR, "middle", 600)
d.t(x + w // 2, y + 44, "apiserver_requested_", 11, INFO, MONO, "middle")
d.t(x + w // 2, y + 58, "deprecated_apis=1", 11, INFO, MONO, "middle")
d.t(x + w // 2, y + 74, "k8s.io/deprecated", 11, MUTED, MONO, "middle")

# A2: Internal Hub 변환기 (유일한 Focal)
x, y, w, h = A2
d.tone(x, y, w, h, ACC, r=6, op="16", sw=1.5)
d.t(x + w // 2, y + 32, "Internal Hub 변환", 14, ACC, KR, "middle", 600)
d.t(x + w // 2, y + 60, "v1beta1 ↔ Hub ↔ v1", 11, INK, MONO, "middle")
d.t(x + w // 2, y + 88, "무손실 Round-trip", 12, MUTED, KR, "middle")
d.t(x + w // 2, y + 112, "단일 객체 키 공유", 12, MUTED, KR, "middle")
d.t(x + w // 2, y + 134, "조회 시 버전 역변환", 12, MUTED, KR, "middle")

# E1: etcd 저장소 (중립 영속 계층, MUTED — INFO와 시각 분리)
x, y, w, h = E1
d.box(x, y, w, h, fill=PAPER2, stroke=MUTED, sw=1.2, r=6)
d.t(x + w // 2, y + 32, "etcd 저장소", 14, INK, KR, "middle", 600)
d.t(x + w // 2, y + 58, "Storage Version", 11, MUTED, MONO, "middle")
d.t(x + w // 2, y + 86, "신규 쓰기:", 12, MUTED, KR, "middle")
d.t(x + w // 2, y + 104, "v1 직렬화", 12, INK, KR, "middle", 600)
d.t(x + w // 2, y + 128, "과거 바이트 해독", 12, MUTED, KR, "middle")

# 4. 범례 (본문 사용 색만 선언, 상태색 4종 + 중립 저장소)
draw_legend(
    d,
    LEG_Y,
    [
        ("Deprecated 경로 (A)", WARN),
        ("GA 권장 경로 (B)", OK),
        ("Hub 변환·쓰기", ACC),
        ("관측·감사", INFO),
        ("etcd 저장소", MUTED),
    ],
)

out = ASSETS / "05-01.api-storage-deprecation.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
