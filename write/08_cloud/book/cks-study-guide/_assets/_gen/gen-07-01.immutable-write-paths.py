# 07-01 §2 — readOnlyRootFilesystem: true 컨테이너에서 파일 쓰기 시도는 마운트 경로에 따라 루트 FS 거부(EROFS), emptyDir 허용, 설정 볼륨 거부의 세 갈래로 나뉜다.
# 본문 근거: 이 노트 ## 2. 「컨테이너를 불변으로 두기」.
# 검증 근거: kind v1.35.0 에서 readOnlyRootFilesystem 만 켠 nginx:1.27 파드는 mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system) 로 시작하지 못하고,
#            /var/run 과 /var/cache/nginx 에 emptyDir 를 붙인 파드는 Running 이 되며, hash 파드의 루트는 ro 이고 /var/x 쓰기는 거부되고 /var/config/hash.txt 는 쌓임.
# 공식 근거: kubernetes.io security-context 의 readOnlyRootFilesystem, volumes 의 emptyDir 수명.
# 타입 스펙: type-flowchart — 시작 타원, 읽기 전용 잠금 단계, 마운트 경로 분기 마름모(focal), 세 결과 타원으로 이어지는 결정 흐름도.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px(1.36%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="72" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 32


W, H = 880, 560
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 07-01 §2",
    "읽기 전용 루트에서 쓰기 경로 분기",
    "readOnlyRootFilesystem: true 가 켜진 컨테이너 프로세스가 파일 쓰기를 시도하면, "
    "대상 마운트 경로에 따라 루트 파일 시스템(/)은 EROFS 로 즉시 거부되고, "
    "emptyDir 마운트(/tmp·/var/cache/nginx)만 쓰기가 허용되며, 기본 읽기 전용인 ConfigMap·Secret 볼륨은 쓰기가 거부되는 결정 흐름도다.",
    "루트는 읽기 전용으로 잠그고, 마운트 경로에 따라 거부·임시 허용·설정 보호가 갈립니다",
)

CX = 440

# 시작 타원 (rx=18)
START_W, START_H, START_Y = 264, 36, 92
d.tone(CX - START_W // 2, START_Y, START_W, START_H, INFO, r=18, op="14", sw=1.2)
d.t(CX, START_Y + 22, "시작: 컨테이너 파일 쓰기 시도", 12, INFO, KR, "middle", 600)

# 화살표 1 (len=28)
S1_Y, S1_H, S1_W = 156, 52, 320
d.arrow([(CX, START_Y + START_H), (CX, S1_Y - 2)], INFO, m="info", sw=1.4)
d.t(CX + 12, START_Y + START_H + 18, "1", 11, INFO, MONO, "start", 600)

# 단계 1 사각형 (rx=6)
d.tone(CX - S1_W // 2, S1_Y, S1_W, S1_H, INFO, r=6, op="12", sw=1.1)
d.t(CX, S1_Y + 22, "읽기 전용 루트 잠금", 13, INK, KR, "middle", 600)
d.t(CX, S1_Y + 42, "readOnlyRootFilesystem: true", 11, MUTED, MONO, "middle")

# 화살표 2 (len=28)
DIA_TOP = 236
DIA_H = 80
DIA_W = 240
DIA_CY = DIA_TOP + DIA_H // 2  # 276
d.arrow([(CX, S1_Y + S1_H), (CX, DIA_TOP - 2)], ACC, m="acc", sw=1.5)
d.t(CX + 12, S1_Y + S1_H + 18, "2", 11, ACC, MONO, "start", 600)

# 결정 마름모 (focal: ACC)
pts = f"{CX},{DIA_TOP} {CX + DIA_W // 2},{DIA_CY} {CX},{DIA_TOP + DIA_H} {CX - DIA_W // 2},{DIA_CY}"
d.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CX, DIA_CY - 4, "대상 마운트 경로", 13, ACC, KR, "middle", 600)
d.t(CX, DIA_CY + 14, "쓰기 대상 판별", 12, MUTED, KR, "middle")

# 3개 분기 열 좌표 (모두 4의 배수)
COL_W = 248
COL_CX = [152, 440, 728]
ACT_Y, ACT_H = 344, 56
OUT_Y, OUT_H = 428, 56

# 분기 화살표 3a / 3b / 3c
d.arrow([(CX - DIA_W // 2, DIA_CY), (COL_CX[0], DIA_CY), (COL_CX[0], ACT_Y - 2)], BAD, m="bad", sw=1.4)
d.t((CX - DIA_W // 2 + COL_CX[0]) // 2, DIA_CY - 10, "3a / 루트 FS", 12, BAD, KR, "middle", 600)

d.arrow([(CX, DIA_TOP + DIA_H), (CX, ACT_Y - 2)], OK, m="ok", sw=1.4)
d.t(CX + 12, DIA_TOP + DIA_H + 18, "3b emptyDir", 12, OK, KR, "start", 600)

d.arrow([(CX + DIA_W // 2, DIA_CY), (COL_CX[2], DIA_CY), (COL_CX[2], ACT_Y - 2)], WARN, m="warn", sw=1.4)
d.t((CX + DIA_W // 2 + COL_CX[2]) // 2, DIA_CY - 10, "3c 설정 볼륨", 12, WARN, KR, "middle", 600)

# 대상 경로 상자 (사각형 rx=6) & 결과 타원 (rx=20)
branches = [
    (COL_CX[0], BAD, "bad", "4a",
     "루트 파일 시스템 (/)", "touch /var/x · /etc", True,
     "EROFS 즉시 거부", "Read-only file system", True),
    (COL_CX[1], OK, "ok", "4b",
     "emptyDir 마운트 경로", "/tmp · /var/cache/nginx", True,
     "쓰기 허용 · 임시 저장", "파드 삭제 시 영구 소멸", False),
    (COL_CX[2], WARN, "warn", "4c",
     "ConfigMap · Secret 볼륨", "기본 읽기 전용 · 원본 분리", False,
     "컨테이너 쓰기 거부", "원본 리소스 변경만 반영", False),
]

for cx, col, mk, step_num, a_t, a_s, a_mono, o_t, o_s, o_mono in branches:
    bx = cx - COL_W // 2
    d.tone(bx, ACT_Y, COL_W, ACT_H, col, r=6, op="12", sw=1.1)
    d.t(cx, ACT_Y + 24, a_t, 13, INK, KR, "middle", 600)
    d.t(cx, ACT_Y + 44, a_s, 11 if a_mono else 12, MUTED, MONO if a_mono else KR, "middle")

    d.arrow([(cx, ACT_Y + ACT_H), (cx, OUT_Y - 2)], col, m=mk, sw=1.4)
    d.t(cx + 12, ACT_Y + ACT_H + 18, step_num, 11, col, MONO, "start", 600)

    d.tone(bx, OUT_Y, COL_W, OUT_H, col, r=20, op="16", sw=1.2)
    d.t(cx, OUT_Y + 24, o_t, 13, col, KR, "middle", 600)
    d.t(cx, OUT_Y + 44, o_s, 11 if o_mono else 12, MUTED, MONO if o_mono else KR, "middle")

LEGEND_Y = 512
assert H - (LEGEND_Y + 24) >= 16
d.legend(
    LEGEND_Y,
    [
        ("쓰기 시도·잠금", INFO),
        ("경로 분기", ACC),
        ("루트 거부(EROFS)", BAD),
        ("임시 쓰기 허용", OK),
        ("설정 읽기 전용", WARN),
    ],
)
d.save("07-01.immutable-write-paths.svg")
