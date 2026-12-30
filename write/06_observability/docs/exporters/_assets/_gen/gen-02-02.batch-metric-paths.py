"""단명 배치 메트릭의 Pushgateway와 Node Exporter textfile 수집 경로 대조 아키텍처.

# 타입 스펙: type-architecture
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED
    RULE, ACC, OK, WARN, INFO = _dd.RULE, _dd.ACC, _dd.OK, _dd.WARN, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def badge(d, cx, cy, txt, col):
    d.o.append(
        f'<circle cx="{cx}" cy="{cy}" r="12" fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>'
    )
    d.t(cx, cy + 4, txt, 11, col, MONO, "middle", 600)


W, H = 1000, 540

d = D(
    W,
    H,
    "PROMETHEUS · EPHEMERAL BATCH METRIC PATHS",
    "단명 배치 메트릭 수집 경로와 라벨·수명 경계",
    "스크레이프 주기보다 짧은 단명 배치 잡이 Pushgateway 경로 A와 Node Exporter textfile 경로 B를 거쳐 Prometheus 스크레이프와 경보 규칙(C1)으로 이어지는 구조와 라벨·수명 경계 대조",
    lead="스크레이프보다 짧은 배치 결과를 Pushgateway와 textfile 두 경로로 넘길 때 라벨과 수명이 갈립니다",
)

# 1. 존 구획 (z-order: zones -> arrows -> nodes, 최대 3개 flat zone)
ZA_X, ZA_Y, ZA_W, ZA_H = 200, 120, 424, 152
d.zone(ZA_X, ZA_Y, ZA_W, ZA_H, "PATH A · SERVICE-LEVEL (PUSHGATEWAY)", size=12, c=MUTED)

ZB_X, ZB_Y, ZB_W, ZB_H = 200, 304, 424, 156
d.zone(ZB_X, ZB_Y, ZB_W, ZB_H, "PATH B · MACHINE-LEVEL (TEXTFILE)", size=12, c=MUTED)

ZP_X, ZP_Y, ZP_W, ZP_H = 772, 120, 212, 340
d.zone(ZP_X, ZP_Y, ZP_W, ZP_H, "PROMETHEUS · ALERT", size=12, c=MUTED)

# 좌표 상수 (모두 4의 배수)
# 좌측 시작 노드: 단명 배치 Job (중립 색으로 수집 INFO와 분리)
SRC_X, SRC_Y, SRC_W, SRC_H = 16, 240, 132, 104
SRC_RX = SRC_X + SRC_W  # 148
SRC_CX = SRC_X + SRC_W // 2  # 82
SRC_CY = SRC_Y + SRC_H // 2  # 292

# 경로 A 노드: Pushgateway (Focal 1곳)
PA_X, PA_Y, PA_W, PA_H = 216, 148, 392, 108
PA_CY = PA_Y + PA_H // 2  # 202
PA_RX = PA_X + PA_W  # 608

# 경로 B 노드 1: 로컬 .prom 파일
PB1_X, PB1_Y, PB1_W, PB1_H = 216, 336, 136, 108
PB1_CY = PB1_Y + PB1_H // 2  # 390
PB1_RX = PB1_X + PB1_W  # 352

# 경로 B 노드 2: Node Exporter
PB2_X, PB2_Y, PB2_W, PB2_H = 420, 336, 188, 108
PB2_CY = PB2_Y + PB2_H // 2  # 390
PB2_RX = PB2_X + PB2_W  # 608

# 우측 Prometheus 노드 1: Scrape & TSDB
PR1_X, PR1_Y, PR1_W, PR1_H = 788, 148, 180, 120
PR1_CX = PR1_X + PR1_W // 2  # 878

# 우측 Prometheus 노드 2: Alerting Rules
PR2_X, PR2_Y, PR2_W, PR2_H = 788, 336, 180, 108
PR2_CX = PR2_X + PR2_W // 2  # 878

# 2. 시작 트리거 표기 (중립색으로 Prometheus 수집과 색 분리)
d.t(SRC_CX, 184, "시작: 배치 실행 종료", 13, INK, KR, "middle", 600)
d.arrow([(SRC_CX, 196), (SRC_CX, SRC_Y)], MUTED, "ar", 1.2, "3 3")

# 3. 직각 화살표 (z-order: 노드보다 먼저, 대각선 금지)
MID1 = 176
# A1: 단명 배치 -> Pushgateway
d.path(
    f"M {SRC_RX} {SRC_CY - 16} H {MID1 - 8} Q {MID1} {SRC_CY - 16} {MID1} {SRC_CY - 24} "
    f"V {PA_CY + 8} Q {MID1} {PA_CY} {MID1 + 8} {PA_CY} H {PA_X}",
    ACC,
    1.5,
    m="acc",
)
badge(d, MID1, PA_CY - 30, "A1", ACC)
d.t(MID1 - 12, PA_CY + 14, "PUT", 11, ACC, MONO, "end", 600)

# B1: 단명 배치 -> 로컬 .prom 파일 (mv 중복 없이 임시 쓰기 표기)
d.path(
    f"M {SRC_RX} {SRC_CY + 16} H {MID1 - 8} Q {MID1} {SRC_CY + 16} {MID1} {SRC_CY + 24} "
    f"V {PB1_CY - 8} Q {MID1} {PB1_CY} {MID1 + 8} {PB1_CY} H {PB1_X}",
    OK,
    1.5,
    m="ok",
)
badge(d, MID1, PB1_CY + 30, "B1", OK)
d.t(MID1 - 12, PB1_CY - 8, "임시 쓰기", 13, OK, KR, "end", 600)

# B2: 로컬 .prom 파일 -> Node Exporter (수평 68px)
B2_MID = (PB1_RX + PB2_X) // 2  # 386
d.arrow([(PB1_RX, PB1_CY), (PB2_X, PB2_CY)], OK, "ok", 1.5)
badge(d, B2_MID, PB1_CY - 26, "B2", OK)
d.t(B2_MID, PB1_CY + 20, ".prom 읽기", 12, OK, KR, "middle", 600)

# A2: Pushgateway -> Prometheus Scrape (수평 직결, 데이터 이동 방향 + 수집/라벨 동작 병기)
A2_MID = (PA_RX + PR1_X) // 2  # 698
d.arrow([(PA_RX, PA_CY), (PR1_X, PA_CY)], ACC, "acc", 1.5)
badge(d, A2_MID, PA_CY - 28, "A2", ACC)
d.t(A2_MID, PA_CY + 18, "scrape", 11, ACC, MONO, "middle", 600)
d.t(A2_MID, PA_CY + 32, "honor_labels: true", 11, ACC, MONO, "middle", 600)

# B3: Node Exporter -> Prometheus Scrape (배지는 수직선 바깥 우측 정렬)
MID2 = 696
PR1_B3_Y = PR1_Y + 108  # 256 (A2 화살표 라벨 하단과 22px 여유)
d.path(
    f"M {PB2_RX} {PB2_CY} H {MID2 - 8} Q {MID2} {PB2_CY} {MID2} {PB2_CY - 8} "
    f"V {PR1_B3_Y + 8} Q {MID2} {PR1_B3_Y} {MID2 + 8} {PR1_B3_Y} H {PR1_X}",
    OK,
    1.5,
    m="ok",
)
badge(d, MID2 + 32, 324, "B3", OK)
d.t(MID2, PB2_CY + 18, "scrape", 11, OK, MONO, "middle", 600)
d.t(MID2, PB2_CY + 36, "호스트 instance", 13, OK, KR, "middle", 600)

# C1: Prometheus Scrape -> Alerting Rules (경로 A·B 합류)
C1_MID_Y = (PR1_Y + PR1_H + PR2_Y) // 2  # 302
d.arrow([(PR1_CX, PR1_Y + PR1_H), (PR2_CX, PR2_Y)], WARN, "warn", 1.5)
badge(d, PR1_CX + 28, C1_MID_Y, "C1", WARN)
d.t(PR1_CX - 16, C1_MID_Y + 4, "규칙 평가", 13, WARN, KR, "end", 600)

# 4. 노드 박스 (z-order: 화살표 뒤)
# 시작 노드 (중립 색)
d.box(SRC_X, SRC_Y, SRC_W, SRC_H, fill=PAPER2, stroke=MUTED, sw=1.1, r=6)
d.t(SRC_CX, SRC_Y + 28, "단명 배치 Job", 13, INK, KR, "middle", 600)
d.t(SRC_CX, SRC_Y + 56, "CronJob · CLI", 11.5, MUTED, MONO, "middle", 400)
d.t(SRC_CX, SRC_Y + 82, "수 초 실행 후 종료", 13, MUTED, KR, "middle", 400)

# 경로 A: Pushgateway (Focal 1곳)
d.tone(PA_X, PA_Y, PA_W, PA_H, ACC, r=6, op="16", sw=1.4)
d.t(PA_X + PA_W // 2, PA_Y + 26, "Pushgateway :9091", 14, ACC, MONO, "middle", 600)
d.t(PA_X + PA_W // 2, PA_Y + 50, "/metrics/job/<JOB_NAME> · PUT 교체", 11.5, INK, MONO, "middle", 400)
d.t(PA_X + PA_W // 2, PA_Y + 74, "메모리 캐시 · TTL 없음(DELETE 전 유지)", 13, INK, KR, "middle", 400)
d.t(PA_X + PA_W // 2, PA_Y + 94, "push_time_seconds", 11, MUTED, MONO, "middle", 400)

# 경로 B1: 로컬 .prom 파일
d.box(PB1_X, PB1_Y, PB1_W, PB1_H, fill=PAPER2, stroke=OK, sw=1.1, r=6)
d.t(PB1_X + PB1_W // 2, PB1_Y + 26, "로컬 .prom 파일", 13, OK, KR, "middle", 600)
d.t(PB1_X + PB1_W // 2, PB1_Y + 50, "*.prom.$$ → mv", 11, INK, MONO, "middle", 400)
d.t(PB1_X + PB1_W // 2, PB1_Y + 74, "삭제·교체 전 유지", 13, INK, KR, "middle", 400)
d.t(PB1_X + PB1_W // 2, PB1_Y + 94, "원자적 교체", 13, MUTED, KR, "middle", 400)

# 경로 B2: Node Exporter
d.box(PB2_X, PB2_Y, PB2_W, PB2_H, fill=PAPER2, stroke=OK, sw=1.1, r=6)
d.t(PB2_X + PB2_W // 2, PB2_Y + 26, "Node Exporter :9100", 13, OK, MONO, "middle", 600)
d.t(PB2_X + PB2_W // 2, PB2_Y + 52, "textfile collector", 11.5, INK, MONO, "middle", 400)
d.t(PB2_X + PB2_W // 2, PB2_Y + 76, "node_textfile_mtime_seconds", 10.2, MUTED, MONO, "middle", 400)
d.t(PB2_X + PB2_W // 2, PB2_Y + 96, "호스트 라벨 자동 상속", 13, MUTED, KR, "middle", 400)

# 우측 P1: Prometheus Scrape
d.box(PR1_X, PR1_Y, PR1_W, PR1_H, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(PR1_CX, PR1_Y + 30, "Prometheus Scrape", 13, INFO, MONO, "middle", 600)
d.t(PR1_CX, PR1_Y + 62, "스크레이프 시각 기록", 13, INK, KR, "middle", 400)
d.t(PR1_CX, PR1_Y + 90, "TSDB 시계열 저장", 13, MUTED, KR, "middle", 400)

# 우측 P2: Alerting Rules
d.box(PR2_X, PR2_Y, PR2_W, PR2_H, fill=PAPER2, stroke=WARN, sw=1.1, r=6)
d.t(PR2_CX, PR2_Y + 26, "Alerting Rules", 13, WARN, MONO, "middle", 600)
d.t(PR2_CX, PR2_Y + 52, "last_success_unixtime", 11, INK, MONO, "middle", 400)
d.t(PR2_CX, PR2_Y + 76, "time() 차이 판정", 13, INK, KR, "middle", 400)
d.t(PR2_CX, PR2_Y + 96, "absent() 미실행 경보", 13, MUTED, KR, "middle", 400)

# 5. 범례 (하단 여유 >= 16px)
d.legend(
    488,
    [
        ("Pushgateway 경로 A", ACC),
        ("textfile 경로 B", OK),
        ("Prometheus 수집", INFO),
        ("경보 평가 C1", WARN),
    ],
)

d.save("02-02.batch-metric-paths.svg")
