#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence — Broker·Worker·State Store·LLM Gateway·LLM 5자 간 캐시 히트 차단·CAS·예산·429 재호출·앱 재검증·DLQ 분기
"""멱등 상태 선점·토큰 예산 제어와 정상·429 백오프·스키마 실패 DLQ 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 1044
LEG_Y = 996
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 서브클래스: 한글 라벨은 KR 13px, ASCII 라벨은 MONO 11px 로 분기하고 open async 화살표를 추가한다."""

    def add_open_markers(s):
        idx = s.o.index("</defs>")
        for mid, col in (("open-info", INFO), ("open-bad", BAD)):
            s.o.insert(
                idx,
                f'<marker id="{mid}" viewBox="0 0 8 8" refX="7" refY="4" '
                f'markerWidth="7" markerHeight="6" orient="auto">'
                f'<polyline points="0 1, 7 4, 0 7" fill="none" stroke="{col}" stroke-width="1.3"/></marker>',
            )

    def lanes_fixed(s, actors, y0=116, lane_w=156):
        s.LX = {}
        for nm, sub, cx in actors:
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(cx, y0 + 21, nm, 13 if has_kr(nm) else 12, INK, KR if has_kr(nm) else MONO, "middle", 600)
            s.t(cx, y0 + 40, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO, "middle")
        s.lane_top = y0 + 48
        return s.LX

    def act(s, actor, y1, y2, c=MUTED):
        x = s.LX[actor]
        s.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
            f'fill="{INK}12" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg_kr(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None, sw=1.5, sub_sz=None):
        x1, x2 = s.LX[a], s.LX[b]
        d_dir = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 6 * d_dir} {y} L {x2 - 8 * d_dir} {y}", c, sw, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        fam = KR if has_kr(label) else MONO
        sz = 13 if has_kr(label) else 11
        s.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            ssz = sub_sz if sub_sz is not None else (13 if has_kr(sub) else 11)
            s.t(mx, y + 18, sub, ssz, MUTED, sfam, "middle")

    def self_kr(s, actor, label, y, c=ACC, mk="acc"):
        x = s.LX[actor]
        s.path(f"M {x + 6} {y - 10} L {x + 52} {y - 10} L {x + 52} {y + 10} L {x + 9} {y + 10}", c, 1.7, m=mk)
        s.t(x + 62, y + 4, label, 13 if has_kr(label) else 11, c, KR if has_kr(label) else MONO, "start", 600)

    def fragment(s, x, y, w, h, op, guard, guard_x, guard_col=MUTED):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
            f'fill="{INK}08" stroke="{INK}38" stroke-width="1"/>'
        )
        s.o.append(
            f'<rect x="{x}" y="{y}" width="42" height="18" rx="2" '
            f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
        )
        s.t(x + 21, y + 12, op, 9, MUTED, MONO, "middle", 600)
        fam = KR if has_kr(guard) else MONO
        sz = 13 if has_kr(guard) else 11
        s.t(guard_x, y + 14, guard, sz, guard_col, fam, "start", 600)


d = KrSeq(
    W,
    H,
    "SEQUENCE · IDEMPOTENT CAS & TOKEN BUDGET GUARDRAIL",
    "멱등 선점·토큰 예산과 정상·429·DLQ 분기",
    "Broker가 ProductCreated 이벤트(event_id=e91, content_hash=h7a)를 비동기 전달하면 보강 워커가 "
    "상태·결과 저장소에서 content_hash 캐시를 조회하고 PENDING_ENRICHMENT에서 GENERATING으로 CAS 선점한다. "
    "캐시 히트·선점 실패 시 외부 호출 없이 즉시 종료하고, 캐시 미스·선점 완료 시 LLM 게이트웨이의 토큰 버킷·일일 예산 "
    "검사를 거쳐 외부·사내 LLM을 호출한다. 429 Retry-After: 4s 일시 오류는 게이트웨이를 거쳐 예산 미차감 상태로 반환돼 "
    "지터 대기 후 게이트웨이로 재호출하며, 200 OK 원시 응답은 게이트웨이 정산 뒤 워커가 직접 앱 재검증·새니타이즈를 "
    "통과한 경우만 COMPLETED·캐시에 저장하고, 지출 한도 400을 제외한 400 초과·안전 거부·스키마 파손은 무재시도로 "
    "product.dlq에 실선 발행 격리하고 FAILED_REVIEW 기본 문구로 폴백한다.",
    lead="중복 이벤트는 캐시·CAS로 즉시 차단하고, 429는 지터 백오프로 재시도하며 비일시 실패는 무재시도 DLQ로 격리합니다",
)
d.add_open_markers()

# 시작 요청 트리거
d.t(24, 100, "시작: ProductCreated · e91 · hash=h7a", 13, INFO, KR, "start", 600)

# 1. 참여자 5명 (도식 #1과 정본 명칭 통일, stride = 200)
actors = [
    ("Broker", "Kafka · DLQ", 100),
    ("보강 워커", "Enrichment Worker", 300),
    ("상태·결과 저장소", "DB · 해시 캐시", 500),
    ("LLM 게이트웨이", "토큰 버킷 · 일일 예산", 700),
    ("외부·사내 LLM", "Structured Output", 900),
]
d.lanes_fixed(actors, y0=116, lane_w=156)
d.rails(980)

# 2. Combined Fragments (배경 레이어 — 활성화 막대와 경계 비충돌)
# ALT #1: 캐시 히트·선점 실패 차단 vs 캐시 미스·선점 완료
d.fragment(248, 280, 316, 112, "ALT", "[캐시 히트 · 선점 실패]", 312, OK)
d.line(256, 336, 556, 336, f"{INK}33", 1.0, "4 3")
d.t(312, 354, "[캐시 미스 · 선점 완료]", 13, INFO, KR, "start", 600)

# OPT: 일시 429/503 재시도 (게이트웨이 일관 경유 + 실제 재호출 연결)
d.fragment(248, 496, 676, 140, "OPT", "[429 / 503 · retry <= 3]", 312, WARN)

# ALT #2: 정상 앱 재검증 통과 vs 비일시 실패 무재시도 격리
d.fragment(76, 652, 848, 316, "ALT", "[200 OK · 앱 검증 통과]", 124, OK)
d.line(84, 824, 916, 824, f"{INK}33", 1.0, "4 3")
d.t(110, 842, "[비일시 실패 · 한도400 제외]", 13, BAD, KR, "start", 600)

# 3. Activation bars (프래그먼트 경계 안쪽 분할)
# Prologue (y=192..268)
d.act("보강 워커", 192, 268, INFO)
d.act("상태·결과 저장소", 240, 268, INFO)
# ALT #1 내부 (y=280..392)
d.act("상태·결과 저장소", 308, 328, OK)
d.act("보강 워커", 308, 328, OK)
d.act("상태·결과 저장소", 368, 384, INFO)
d.act("보강 워커", 368, 384, INFO)
# LLM 호출 (y=404..484)
d.act("보강 워커", 408, 444, WARN)
d.act("LLM 게이트웨이", 420, 476, WARN)
d.act("외부·사내 LLM", 460, 480, WARN)
# OPT 내부 (y=496..636)
d.act("외부·사내 LLM", 532, 548, WARN)
d.act("LLM 게이트웨이", 536, 580, WARN)
d.act("보강 워커", 568, 624, WARN)
d.act("LLM 게이트웨이", 608, 628, WARN)
# ALT #2 Region 1 내부 (y=652..824)
d.act("외부·사내 LLM", 684, 700, INFO)
d.act("LLM 게이트웨이", 688, 728, INFO)
d.act("보강 워커", 716, 812, ACC)
d.act("상태·결과 저장소", 796, 812, OK)
# ALT #2 Region 2 내부 (y=824..968)
d.act("외부·사내 LLM", 864, 880, BAD)
d.act("LLM 게이트웨이", 868, 904, BAD)
d.act("보강 워커", 892, 960, BAD)
d.act("상태·결과 저장소", 948, 964, BAD)

# 4. 시간순 메시지 교환 (게이트웨이 일관 경유 · 비동기 발행 실선)
# Prologue (1..2)
d.msg_kr("Broker", "보강 워커", "1 ProductCreated", 192, INFO, mk="open-info", dash=None, sub="e91 · hash=h7a")
d.msg_kr("보강 워커", "상태·결과 저장소", "2 멱등 조회·CAS 선점", 240, INFO, mk="info", sub="PENDING_ENRICHMENT → GENERATING", sub_sz=9.5)

# ALT #1 (3a / 3b)
d.msg_kr("상태·결과 저장소", "보강 워커", "3a 캐시 반영 · 호출 생략", 320, OK, mk="ok", dash="4 3")
d.msg_kr("상태·결과 저장소", "보강 워커", "3b 캐시 미스 · 선점 완료", 380, INFO, mk="info", dash="4 3")

# 호출 (4..5)
d.msg_kr("보강 워커", "LLM 게이트웨이", "4 예산 검사 · 요청 (예시 1,200 tok)", 424, WARN, mk="warn", lx=600)
d.msg_kr("LLM 게이트웨이", "외부·사내 LLM", "5 추론 호출 (JSON Schema)", 464, WARN, mk="warn", sub="timeout=15s", lx=800)

# OPT (6a..7)
d.msg_kr("외부·사내 LLM", "LLM 게이트웨이", "6a 429 Retry-After: 4s", 540, WARN, mk="warn", dash="4 3", lx=800)
d.msg_kr("LLM 게이트웨이", "보강 워커", "6b 429 전달 (예산 미차감)", 576, WARN, mk="warn", dash="4 3", lx=600)
d.msg_kr("보강 워커", "LLM 게이트웨이", "7 지터 대기 후 재호출", 616, WARN, mk="warn", dash=None, lx=600)

# ALT #2 Region 1 (8a..10a) — 9a가 유일한 Focal (ACC)
d.msg_kr("외부·사내 LLM", "LLM 게이트웨이", "8a 200 OK (원시 JSON)", 692, INFO, mk="info", dash="4 3", lx=800)
d.msg_kr("LLM 게이트웨이", "보강 워커", "토큰 정산 · 응답 반환", 720, INFO, mk="info", dash="4 3", lx=600)
d.self_kr("보강 워커", "9a 앱 재검증 · 새니타이즈", 756, ACC, mk="acc")
d.msg_kr("보강 워커", "상태·결과 저장소", "10a COMPLETED · 캐시 저장", 804, OK, mk="ok", lx=400)

# ALT #2 Region 2 (8b..10b) — 9b 비동기 발행 실선 (open-bad)
d.msg_kr("외부·사내 LLM", "LLM 게이트웨이", "8b 400 초과 · 파손 · 거부", 872, BAD, mk="bad", dash="4 3", lx=800)
d.msg_kr("LLM 게이트웨이", "보강 워커", "비일시 실패 반환", 900, BAD, mk="bad", dash="4 3", lx=600)
d.msg_kr("보강 워커", "Broker", "9b product.dlq 격리", 932, BAD, mk="open-bad", dash=None, lx=200)
d.msg_kr("보강 워커", "상태·결과 저장소", "10b FAILED_REVIEW · 폴백", 956, BAD, mk="bad", lx=400)

d.legend(
    LEG_Y,
    [
        ("이벤트·멱등·응답", INFO),
        ("예산·429 백오프", WARN),
        ("앱 재검증·새니타이즈 (핵심)", ACC),
        ("캐시 차단·완료 확정", OK),
        ("무재시도 DLQ·폴백", BAD),
    ],
)

out = ASSETS / "01-02.idempotent-token-budget-seq.svg"
d.save(str(out))
print("wrote", out.name)
