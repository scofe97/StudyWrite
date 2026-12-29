# 타입 스펙: type-architecture
# 23-01 불변 루트 파일시스템과 emptyDir 쓰기 분리 — 설정·코드↔토폴로지 이중 포컬 연결
# 본문: readOnlyRootFilesystem: true 가 컨테이너 루트 이미지 레이어를 읽기 전용(EROFS)으로
#   잠그고, 앱이 실제로 써야 하는 /tmp·/var/run 경로만 emptyDir 볼륨으로 마운트해 쓰기를 분리한다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, BAD, PAPER, PAPER2, KR, MONO
from ddx import fit, ring_label

W, H = 960, 608

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 23-01",
    "readOnlyRootFilesystem과 emptyDir 쓰기 경로 분리",
    "좌측 Pod 매니페스트의 readOnlyRootFilesystem: true 와 emptyDir volumeMounts·volumes 설정이 우측 컨테이너 루트 파일시스템의 EROFS 읽기 전용 잠금과 /tmp·/var/run 쓰기 허용 경계로 1:1 연결되는 구조",
    lead="시작: web-app 기동 시 루트 이미지 레이어는 읽기 전용으로 잠기고 지정 경로만 emptyDir 로 마운트됩니다",
)

# ── 좌측 존: Pod 매니페스트 ─────────────────────────────────────────────────
LZ_X, LZ_Y, LZ_W, LZ_H = 20, 108, 396, 428
d.o.append(
    f'<rect x="{LZ_X}" y="{LZ_Y}" width="{LZ_W}" height="{LZ_H}" rx="8" '
    f'fill="none" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="6 4"/>'
)
ring_label(d, LZ_X, LZ_Y, "POD 매니페스트 (web-app)", 13, MUTED, off=16)

# 코드 카드
CX, CY, CW, CH = 32, 132, 372, 392
d.box(CX, CY, CW, CH, PAPER2, RULE, 0.9, 6)

# 하이라이트 행 먼저 그리기 (z-order: 하이라이트 → 텍스트)
ROW = 22
BASE_TY = 156

# 7번 줄 (idx 6): readOnlyRootFilesystem: true (핵심 잠금 — ACC)
RO_IDX = 6
RO_Y = BASE_TY + RO_IDX * ROW
d.o.append(
    f'<rect x="{CX + 8}" y="{RO_Y - 14}" width="{CW - 16}" height="20" rx="4" '
    f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.4"/>'
)

# 9~12번 줄 (idx 8..11): volumeMounts (mountPath: /tmp, /var/run) (OK)
VM_Y0 = BASE_TY + 8 * ROW - 14
VM_H = 3 * ROW + 20
d.o.append(
    f'<rect x="{CX + 8}" y="{VM_Y0}" width="{CW - 16}" height="{VM_H}" rx="4" '
    f'fill="{OK}14" stroke="{OK}" stroke-width="1.2"/>'
)

# 14~17번 줄 (idx 13..16): volumes (emptyDir: {}) (OK 점선 보조 표시)
VOL_Y0 = BASE_TY + 13 * ROW - 14
VOL_H = 3 * ROW + 20
d.o.append(
    f'<rect x="{CX + 8}" y="{VOL_Y0}" width="{CW - 16}" height="{VOL_H}" rx="4" '
    f'fill="{OK}0a" stroke="{OK}" stroke-width="0.9" stroke-dasharray="4 3"/>'
)

YAML_LINES = [
    ("01 apiVersion: v1", MUTED),
    ("02 kind: Pod", MUTED),
    ("03 spec:", MUTED),
    ("04   containers:", MUTED),
    ("05   - name: app", MUTED),
    ("06     securityContext:", INK),
    ("07       readOnlyRootFilesystem: true", ACC),
    ("08     volumeMounts:", INK),
    ("09     - name: tmp", OK),
    ("10       mountPath: /tmp", OK),
    ("11     - name: run", OK),
    ("12       mountPath: /var/run", OK),
    ("13   volumes:", INK),
    ("14   - name: tmp", OK),
    ("15     emptyDir: {sizeLimit: 128Mi}", OK),
    ("16   - name: run", OK),
    ("17     emptyDir: {sizeLimit: 16Mi}", OK),
]

for idx, (line, col) in enumerate(YAML_LINES):
    wt = 600 if col in (ACC, OK) and idx < 13 else 400
    fit(line, 11.5, CW - 24, line)
    d.o.append(
        f'<text x="{CX + 14}" y="{BASE_TY + idx * ROW}" xml:space="preserve" '
        f'text-anchor="start" font-family="{MONO}" font-size="11.5" '
        f'font-weight="{wt}" fill="{col}">{esc(line)}</text>'
    )

# ── 우측 존: 컨테이너 런타임 파일시스템 경계 ────────────────────────────────
RZ_X, RZ_Y, RZ_W, RZ_H = 524, 108, 416, 428
d.o.append(
    f'<rect x="{RZ_X}" y="{RZ_Y}" width="{RZ_W}" height="{RZ_H}" rx="8" '
    f'fill="none" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="6 4"/>'
)
ring_label(d, RZ_X, RZ_Y, "컨테이너 파일시스템 경계", 13, MUTED, off=16)

# 상단 카드: / 루트 이미지 레이어 (ACC)
TOP_X, TOP_Y, TOP_W, TOP_H = 540, 148, 384, 152
d.tone(TOP_X, TOP_Y, TOP_W, TOP_H, ACC, 6, "12", 1.4)
d.t(TOP_X + 16, TOP_Y + 28, "/ 루트 이미지 레이어 (RO 잠금)", 14, ACC, KR, "start", 600)
d.t(TOP_X + 16, TOP_Y + 50, "/bin · /etc · /usr · /app 읽기 전용", 13, MUTED, KR, "start")

# 내부 쓰기 거부 스트립 (BAD)
DENY_X, DENY_Y, DENY_W, DENY_H = TOP_X + 16, TOP_Y + 68, TOP_W - 32, 68
d.tone(DENY_X, DENY_Y, DENY_W, DENY_H, BAD, 5, "14", 1.1)
d.t(DENY_X + 14, DENY_Y + 27, "차단: 바이너리 내려받기 · 설정 변조", 13, BAD, KR, "start", 600)
d.t(DENY_X + 14, DENY_Y + 50, "EROFS: Read-only file system", 12, INK, MONO, "start")

# 하단 카드: /tmp · /var/run emptyDir (OK)
BOT_X, BOT_Y, BOT_W, BOT_H = 540, 340, 384, 152
d.tone(BOT_X, BOT_Y, BOT_W, BOT_H, OK, 6, "10", 1.2)
d.t(BOT_X + 16, BOT_Y + 28, "/tmp · /var/run (emptyDir RW)", 14, OK, KR, "start", 600)
d.t(BOT_X + 16, BOT_Y + 50, "임시 볼륨 · sizeLimit 상한", 13, MUTED, KR, "start")

# 우측 하단 2개 경로 카드
SUB_Y, SUB_H, SUB_W, SUB_GAP = BOT_Y + 68, 68, 168, 16
S1_X = BOT_X + 16
S2_X = S1_X + SUB_W + SUB_GAP

d.box(S1_X, SUB_Y, SUB_W, SUB_H, PAPER, OK, 1.0, 5)
d.t(S1_X + SUB_W // 2, SUB_Y + 27, "/tmp", 13, OK, MONO, "middle", 600)
d.t(S1_X + SUB_W // 2, SUB_Y + 50, "JVM · Tomcat workdir", 12, INK, MONO, "middle")

d.box(S2_X, SUB_Y, SUB_W, SUB_H, PAPER, OK, 1.0, 5)
d.t(S2_X + SUB_W // 2, SUB_Y + 27, "/var/run", 13, OK, MONO, "middle", 600)
d.t(S2_X + SUB_W // 2, SUB_Y + 50, "PID · 앱 유닉스 소켓", 13, INK, KR, "middle")

# ── 중앙 연결선 (직각 경로, 교차 없음) ────────────────────────────────────
# 연결 1: readOnlyRootFilesystem: true → / 루트 이미지 레이어 (ACC)
P1_SY = RO_Y - 4
P1_DY = TOP_Y + 76
MID_X = 468
d.arrow([(CX + CW - 8, P1_SY), (MID_X, P1_SY), (MID_X, P1_DY), (TOP_X - 4, P1_DY)], ACC, "acc", 1.6)
d.t(MID_X, P1_DY - 16, "1 RO 잠금", 13, ACC, KR, "middle", 600)

# 연결 2: volumeMounts (/tmp, /var/run) → emptyDir RW (OK)
P2_SY = VM_Y0 + VM_H // 2
P2_DY = BOT_Y + 76
d.arrow([(CX + CW - 8, P2_SY), (MID_X, P2_SY), (MID_X, P2_DY), (BOT_X - 4, P2_DY)], OK, "ok", 1.6)
d.t(MID_X, P2_DY + 24, "2 RW 마운트", 13, OK, KR, "middle", 600)

# ── 범례 (여유 24px 확보: 608 - (560 + 24) = 24 >= 16) ─────────────────────
LEG_Y = 560
d.legend(
    LEG_Y,
    [
        ("루트 FS 잠금", ACC),
        ("쓰기 거부 (EROFS)", BAD),
        ("emptyDir 쓰기 허용", OK),
    ],
)

d.save("23-01.rootfs-emptydir-mount.svg")
print("ok gen-23-01.rootfs-emptydir-mount")
