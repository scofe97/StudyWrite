#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Apache Tomcat 10.1.63 TaskQueue·ThreadPoolExecutor + Nginx ngx_http_proxy_module(proxy_read_timeout 60s) + Spring Boot 3.5.0 ServerProperties
# 타입 스펙: type-sequence
"""CPU 5% 한산 상태에서 Tomcat 워커 풀(200/200 WAITING) 고갈로 201번째 요청이 60s 504를 겪고 미취소 실행되는 시퀀스."""
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
LANE_W = 216
NAMES = [
    ("Nginx (앞단 프록시)", "proxy_read_timeout 60s"),
    ("Tomcat 작업 스레드 풀", "200/200 I/O 대기 · CPU 5%"),
    ("느린 외부 API · DB", "응답 75s · 락 점유"),
]
LANES_Y = 104
STRIDE = 52

# 레인 중심 x (4px 격자, 왼쪽 시간 눈금 여백 60px 확보)
CX = [180, 476, 772]
NGX, TOM, EXT = CX

# 세로 배치 (4px 격자)
Y = [LANES_Y + 76 + STRIDE * i for i in range(8)]
BOTTOM = Y[-1] + 28
LEGEND_Y = BOTTOM + 16
H = LEGEND_Y + 44
assert W % 4 == 0 and H % 4 == 0 and H - (LEGEND_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_legend(d, y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 92
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
        x += 44 + int(sum(13.5 if "가" <= ch <= "힣" else 7.8 for ch in lab))
    assert x <= d.w - 16, f"legend overflow: {x} > {d.w - 16}"


d = D(
    W,
    H,
    "SEQUENCE · CPU IDLE THREAD STARVATION",
    "CPU 한산 중 작업 스레드 풀 고갈과 미취소 실행",
    "Nginx, Tomcat 작업 스레드 풀(200/200 I/O 대기, CPU 5%), 느린 외부 API·DB 사이에서 #201 요청이 TaskQueue에 갇혀 60s proxy_read_timeout 504를 받고, 앞단 FIN 뒤에도 취소 없이 실행 후 응답 쓰기에서 ClientAbortException이 발생하는 흐름",
    lead=None,
)
# 한 줄 요약 12px (폭 920 대비 1.3% 이상 확보, dd.py 무수정)
d.t(
    12,
    76,
    "200개 작업 스레드가 대기하면 CPU 5%에서도 #201이 큐에 갇혀 60s 504를 맞고, 종료 뒤에도 실행된다",
    12,
    MUTED,
    KR,
    "start",
)

# 일방 통지(FIN)용 열린 화살촉 마커 추가
open_bad = (
    f'<marker id="open-bad" viewBox="0 0 8 8" refX="7" refY="4" '
    f'markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{BAD}" stroke-width="1.4"/>'
    f'</marker>'
)
idx_defs_end = d.o.index("</defs>")
d.o.insert(idx_defs_end, open_bad)

# 1. 레인 머리 (focal: Tomcat 작업 스레드 풀 한 곳)
for i, (nm, sub) in enumerate(NAMES):
    x = CX[i]
    if i == 1:
        d.o.append(
            f'<rect x="{x - LANE_W / 2}" y="{LANES_Y}" width="{LANE_W}" height="52" '
            f'rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.box(x - LANE_W / 2, LANES_Y, LANE_W, 52, PAPER2, RULE, 1.0)
    d.t(x, LANES_Y + 22, nm, 13, ACC if i == 1 else INK, KR, "middle", 600)
    sub_kr = has_kr(sub)
    d.t(x, LANES_Y + 41, sub, 12 if sub_kr else 11, MUTED, KR if sub_kr else MONO)

# 2. 생명선 + 왼쪽 시간 눈금
for x in CX:
    d.line(x, LANES_Y + 56, x, BOTTOM, RULE, 1.0, "3 6")

for y_tick, t_lab in [
    (Y[0], "t=0s"),
    (Y[3], "t=60s"),
    (Y[5], "t=75s"),
    (Y[7], "t>75s"),
]:
    d.t(56, y_tick + 4, t_lab, 11, SOFT, MONO, "end", 600)
    d.line(60, y_tick, 68, y_tick, RULE, 0.8)


# 3. 활성 막대 (Tomcat 풀은 Y[0]~Y[7] 내내 점유 유지)
def bar(x, y0, y1):
    d.o.append(
        f'<rect x="{x - 4}" y="{y0}" width="8" height="{y1 - y0}" '
        f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
    )


bar(TOM, Y[0] - 8, Y[7] + 8)   # 200개 작업 스레드 전 구간 점유
bar(EXT, Y[1] - 8, Y[5] + 8)   # 선행 동기 호출 75s 점유
bar(EXT, Y[6] - 8, Y[6] + 12)  # 뒤늦은 DB/외부 I/O 실행


# 4. 메시지·칩 헬퍼
def call(a, b, label, y, sub=None, c=MUTED, mk="ar", dash=None):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    l_kr = has_kr(label)
    d.t(mx, y - 9, label, 13 if l_kr else 12, INK if c == MUTED else c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = has_kr(sub)
        d.t(mx, y + 17, sub, 12 if s_kr else 11, MUTED, KR if s_kr else MONO)


def ret(a, b, y, label, sub, c, mk):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash="6 4")
    mx = (x1 + x2) / 2
    l_kr = has_kr(label)
    d.t(mx, y - 9, label, 13 if l_kr else 12, c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = has_kr(sub)
        d.t(mx, y + 17, sub, 12 if s_kr else 11, MUTED, KR if s_kr else MONO)


def state_chip(lane_idx, y, txt, c, dx=0):
    x = CX[lane_idx] + dx
    kr = has_kr(txt)
    sz = 13 if kr else 12
    tw = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)
    w = int((tw + 24 + 3) // 4 * 4)
    d.o.append(
        f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" '
        f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600)


# 5. 시퀀스 전개 (Focal 색 ACC 는 Tomcat 헤더 테두리 전용, 화살표는 상태색 4종)
call(0, 1, "1 시작: 요청 #1~200 유입", Y[0], "작업 스레드 200/200 할당", INFO, "info")
call(1, 2, "2 동기 I/O 대기 (75s)", Y[1], "I/O 대기 · CPU 5% (#201 대표)", WARN, "warn")
call(0, 1, "3 요청 #201 전달", Y[2], "TaskQueue(대기열) · 가용 0", WARN, "warn")
# TOM 활성 막대(연속)와 겹치지 않도록 우측 콜아웃으로 배치
d.line(TOM + 4, Y[3], TOM + 16, Y[3], WARN, 1.1)
state_chip(1, Y[3], "TaskQueue 60s 정체", WARN, dx=96)
state_chip(0, Y[3], "60s 만료 → 504 반환", BAD)
call(0, 1, "4 #201 소켓 종료 (FIN)", Y[4], "proxy_read_timeout 60s", BAD, "open-bad", dash="5 4")
ret(2, 1, Y[5], "5 선행 응답 완료 (75s)", "작업 스레드 1개 복귀", OK, "ok")
call(1, 2, "6 #201 미취소 실행", Y[6], "종료 뒤에도 쿼리·락 실행", BAD, "bad")
ret(1, 0, Y[7], "7 #201 응답 쓰기 실패", "Broken pipe → ClientAbort", BAD, "bad")

draw_legend(
    d,
    LEGEND_Y,
    [
        ("요청 유입", INFO),
        ("큐·I/O 대기", WARN),
        ("포화 대상(Focal)", ACC),
        ("504·미취소·실패", BAD),
        ("선행 완료", OK),
    ],
)

out = ASSETS / "01-02.cpu-idle-thread-starvation.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
