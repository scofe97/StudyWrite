# 타입 스펙: type-process
# 07-04 §3 Jenkins 코어·플러그인 업그레이드 4단계 흐름과 배포 형태별 적용 경로
"""07-04 코어·플러그인 업그레이드 4단계 흐름과 검증 게이트 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.upgrade-flow.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 를 건드리지 않고 lead·범례 한글 13px 및 내부 존 헤더를 적용한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track_zone(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 22, label, 13, c, KR if is_kr(label) else MONO, "start", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W = 960

# 상단 존: 4단계 업그레이드 파이프라인 + 검증 게이트 분기 (모든 좌표 4의 배수)
Z1_X, Z1_Y, Z1_W, Z1_H = 20, 96, 920, 288
COL4_X = [36, 268, 500, 732]  # stride=232, w=192, gap=40 (centers: 132, 364, 596, 828)
BOX4_W, BOX4_H = 192, 108
S_Y = 136
OUT_Y = 308
OUT_H = 60

# 하단 존: 3단계 배포 형태별 적용 경로 (패키지·WAR / Docker / Helm)
Z2_X, Z2_Y, Z2_W, Z2_H = 20, 404, 920, 184
COL3_X = [36, 348, 660]  # stride=312, w=264, gap=48 (centers: 168, 480, 792)
BOX3_W, BOX3_H = 264, 100
BUS_Y = 448
R2_Y = 472

LEG_Y = 612
H = LEG_Y + 48  # 660 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0


def draw_stage(d, x, y, title, line1, line2, line3, color, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX4_W}" height="{BOX4_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, BOX4_W, BOX4_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, BOX4_W, BOX4_H, color, 6, "12", 1.1)
    cx = x + BOX4_W // 2
    t_col = ACC if focal else (WARN if color == WARN else INK)
    d.t(cx, y + 24, title, 13, t_col, KR, "middle", 600)
    for idx, (txt, dy) in enumerate(((line1, 50), (line2, 74), (line3, 96))):
        kr = is_kr(txt)
        sz = 13 if kr else 11
        col = INK if (focal and idx == 0) else (ACC if (focal and idx == 2) else MUTED)
        d.t(cx, y + dy, txt, sz, col, KR if kr else MONO, "middle", 500 if (focal and idx == 0) else 400)


def draw_target(d, x, y, title, line1, line2, color):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX3_W}" height="{BOX3_H}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, BOX3_W, BOX3_H, color, 6, "12", 1.1)
    cx = x + BOX3_W // 2
    t_col = WARN if color == WARN else INK
    d.t(cx, y + 26, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 54, line1, 11, MUTED, MONO, "middle", 400)
    d.t(cx, y + 82, line2, 13, WARN if color == WARN else MUTED, KR if is_kr(line2) else MONO, "middle", 400)


d = D2(
    W,
    H,
    "JENKINS · UPGRADE FLOW & VERIFICATION GATES",
    "Jenkins 코어·플러그인 업그레이드 4단계 흐름과 검증 게이트",
    "사전 점검(JDK 하한·requiredCore·JCasC·분리 플러그인)에서 jpm 플러그인 굽기(Docker·Helm ref/plugins, WAR plugins/), "
    "배포 형태별 적용(패키지·WAR, Docker, Helm), 기동·검증 게이트를 거쳐 4a 컷오버 통과 또는 4b 롤백으로 분기하는 절차",
    lead="사전 점검과 플러그인 굽기를 마친 뒤 배포 적용과 검증 게이트를 통과해야 컷오버로 진행합니다",
)

# 1. 두 영역 존 (내부 헤더 배치 → text-box advice 0)
d.track_zone(Z1_X, Z1_Y, Z1_W, Z1_H, "시작: 목표 LTS 확정 -> 4단계 업그레이드 파이프라인")
d.track_zone(Z2_X, Z2_Y, Z2_W, Z2_H, "3단계 배포 형태별 적용 경로")

# 2. 연결선 (노드보다 먼저 그려 z-order 유지)
s_mid = S_Y + BOX4_H // 2  # 190
d.arrow([(COL4_X[0] + BOX4_W, s_mid), (COL4_X[1] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[1] + BOX4_W, s_mid), (COL4_X[2] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[2] + BOX4_W, s_mid), (COL4_X[3] - 2, s_mid)], ACC, "acc", 1.6)

# 선행 조건 -> 1 사전 점검 (점선 트리거)
cx0 = COL4_X[0] + BOX4_W // 2  # 132
d.arrow([(cx0, OUT_Y), (cx0, S_Y + BOX4_H + 2)], INFO, "info", 1.3, dash="4 3")
d.t(cx0 + 12, S_Y + BOX4_H + 38, "운영 진입 전", 13, MUTED, KR, "start", 400)

# 3 배포 적용 -> 하단 3카드 분기 버스 (x=480 수직 채널, 교차 없음)
cx_c0 = COL3_X[0] + BOX3_W // 2  # 168
cx_c1 = COL3_X[1] + BOX3_W // 2  # 480
cx_c2 = COL3_X[2] + BOX3_W // 2  # 792
d.path(f"M {COL4_X[2] + 24} {S_Y + BOX4_H} L {COL4_X[2] + 24} {S_Y + BOX4_H + 16} L {cx_c1} {S_Y + BOX4_H + 16} L {cx_c1} {BUS_Y}", WARN, 1.4, dash="4 3")
d.line(cx_c0, BUS_Y, cx_c2, BUS_Y, WARN, 1.4, dash="4 3")
for tx in (cx_c0, cx_c1, cx_c2):
    d.arrow([(tx, BUS_Y), (tx, R2_Y - 2)], WARN, "warn", 1.4)

# 4 기동·검증 게이트 -> 4a 컷오버 개방 (좌측, OK) / 4b 롤백 분기 (우측, BAD)
cx2 = COL4_X[2] + BOX4_W // 2  # 596
cx3 = COL4_X[3] + BOX4_W // 2  # 828
pass_x = COL4_X[3] + 44  # 776
rail_y = 280
d.arrow([(pass_x, S_Y + BOX4_H), (pass_x, rail_y), (cx2, rail_y), (cx2, OUT_Y - 2)], OK, "ok", 1.5)
d.t((pass_x + cx2) // 2, rail_y - 10, "통과", 13, OK, KR, "middle", 600)

fail_x = COL4_X[3] + 136  # 868
d.arrow([(fail_x, S_Y + BOX4_H), (fail_x, OUT_Y - 2)], BAD, "bad", 1.5)
d.t(fail_x - 12, S_Y + BOX4_H + 38, "검증 실패", 13, BAD, KR, "end", 600)

# 3. 상단 4단계 노드
draw_stage(d, COL4_X[0], S_Y, "1 사전 점검", "JDK 하한 · requiredCore", "JCasC 삭제 키", "분리 플러그인 대조", INFO)
draw_stage(d, COL4_X[1], S_Y, "2 플러그인 굽기", "jpm(플러그인 관리)", "Docker·Helm: ref/plugins", "WAR: plugins/ 배치", INFO)
draw_stage(d, COL4_X[2], S_Y, "3 배포 적용", "/quietDown · 사전 백업", "형태별 교체", "plugins/·로그 정리", WARN)
draw_stage(d, COL4_X[3], S_Y, "4 기동·검증 게이트", "copy_reference_file.log", "JCasC · Agent 연결", "대표 빌드 확인", ACC, focal=True)

# 4. 상단 존 하단 박스 3개 (선행 조건 · 4a 좌 · 4b 우)
PRE_W = 412  # x: 36..448 (x=480 수직 채널과 32px 여백)
d.box(COL4_X[0], OUT_Y, PRE_W, OUT_H, PAPER2, RULE, 1.0, 6)
d.t(COL4_X[0] + PRE_W // 2, OUT_Y + 24, "선행 조건 · Java 21 선전환 + 비운영 리허설", 13, INK, KR, "middle", 600)
d.t(COL4_X[0] + PRE_W // 2, OUT_Y + 46, "운영 복제본에서 1~4단계 전 과정 사전 검증", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{COL4_X[2]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[2], OUT_Y, BOX4_W, OUT_H, OK, 6, "14", 1.2)
d.t(cx2, OUT_Y + 24, "4a 컷오버 개방", 13, OK, KR, "middle", 600)
d.t(cx2, OUT_Y + 46, "Webhook·트래픽 개방", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{COL4_X[3]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[3], OUT_Y, BOX4_W, OUT_H, BAD, 6, "14", 1.2)
d.t(cx3, OUT_Y + 24, "4b 롤백 분기", 13, BAD, KR, "middle", 600)
d.t(cx3, OUT_Y + 46, "plugins/ · 전체 복원", 13, MUTED, KR, "middle")

# 5. 하단 존: 배포 형태별 적용 경로 카드 3개
draw_target(d, COL3_X[0], R2_Y, "패키지 · WAR (systemd)", "apt · dnf · jenkins.war", "GPG 키 · 정지 후 교체", INFO)
draw_target(d, COL3_X[1], R2_Y, "Docker (단일 컨테이너)", "2.x-jdk21 · ref/plugins", "copy_reference_file 적용", INFO)
draw_target(d, COL3_X[2], R2_Y, "Kubernetes (Helm)", "installPlugins · overwritePlugins", "FromImage: 빈 목록 시 무동작", WARN)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("기본 흐름", INFO),
        ("백업·함정 주의", WARN),
        ("검증 게이트", ACC),
        ("컷오버 통과", OK),
        ("롤백 분기", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.upgrade-flow.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
