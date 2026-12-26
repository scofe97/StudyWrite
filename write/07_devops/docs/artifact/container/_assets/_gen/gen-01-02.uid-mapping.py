# 타입 스펙: type-data-flow
# 01-02 user namespace 와 UID 매핑 구조 (moby/buildkit rootless 이미지 기준 값)
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 448


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 보조 클래스."""

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 48 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


d = D13(
    W, H,
    "DEVOPS · CONTAINER · 01-02",
    "user namespace 와 UID 매핑 데이터 흐름",
    "RUN 안 UID 0 은 빌더 사용자 자신의 UID 1000 으로, UID 1~65536 은 /etc/subuid 로 위임받은 100000~165535 로 바뀌는 구조",
    lead=None,
)
d.t(12, 74, "RUN 안 UID → /proc/[pid]/uid_map 매핑 규칙 → 호스트에서 보이는 비특권 UID", 13, MUTED, KR, "start")

Y0 = 100
ROW_A = Y0 + 60
ROW_B = Y0 + 132
ROW_H = 60
SIDE_H = 208
MID_H = 248

# 1. 좌측: RUN 컨테이너 안
C_X, C_W = 24, 248
d.box(C_X, Y0, C_W, SIDE_H, PAPER2, RULE, 1.0, 8)
d.t(C_X + 16, Y0 + 28, "RUN 컨테이너 안", 14, INFO, KR, "start", 600)
d.tone(C_X + 16, ROW_A, C_W - 32, ROW_H, INFO, 6, "14", 1.2)
d.t(C_X + C_W // 2, ROW_A + 24, "UID 0 (root)", 13, INK, MONO, "middle", 600)
d.t(C_X + C_W // 2, ROW_A + 48, "apk · apt 용 root", 13, MUTED, KR, "middle")
d.box(C_X + 16, ROW_B, C_W - 32, ROW_H, PAPER, RULE, 0.9, 6)
d.t(C_X + C_W // 2, ROW_B + 24, "UID 1 ~ 65536", 13, INK, MONO, "middle", 600)
d.t(C_X + C_W // 2, ROW_B + 48, "이미지 일반 계정", 13, MUTED, KR, "middle")

# 2. 중앙: uid_map — FOCAL
M_X, M_W = 324, 312
d.tone(M_X, Y0, M_W, MID_H, ACC, 6, "16", 1.4)
d.t(M_X + 16, Y0 + 24, "/proc/[pid]/uid_map", 13, ACC, MONO, "start", 600)
d.t(M_X + 24, Y0 + 48, "안쪽 UID · 바깥 UID · 개수", 13, MUTED, KR, "start", 600)
d.box(M_X + 16, ROW_A, M_W - 32, ROW_H, PAPER, RULE, 0.9, 6)
d.t(M_X + 28, ROW_A + 24, "0     1000     1", 13, INK, MONO, "start", 600)
d.t(M_X + 28, ROW_A + 48, "자기 UID 1개", 13, MUTED, KR, "start")
d.box(M_X + 16, ROW_B, M_W - 32, ROW_H, PAPER, RULE, 0.9, 6)
d.t(M_X + 28, ROW_B + 24, "1     100000   65536", 13, ACC, MONO, "start", 600)
d.t(M_X + 28, ROW_B + 48, "/etc/subuid · user:100000:65536", 11, MUTED, MONO, "start")
# 두 줄 전체의 작성자 표시
WR_Y, WR_H = Y0 + 204, 32
d.tone(M_X + 16, WR_Y, M_W - 32, WR_H, ACC, 6, "10", 0.9)
d.t(M_X + M_W // 2, WR_Y + 21, "두 줄 작성: newuidmap (setuid)", 13, ACC, KR, "middle", 600)

# 3. 우측: 호스트에서 보이는 UID
H_X, H_W = 688, 248
d.box(H_X, Y0, H_W, SIDE_H, PAPER2, RULE, 1.0, 8)
d.t(H_X + 16, Y0 + 28, "호스트에서 보이는 UID", 14, OK, KR, "start", 600)
d.tone(H_X + 16, ROW_A, H_W - 32, ROW_H, OK, 6, "14", 1.2)
d.t(H_X + H_W // 2, ROW_A + 24, "UID 1000", 13, INK, MONO, "middle", 600)
d.t(H_X + H_W // 2, ROW_A + 48, "빌더 사용자 자신", 13, MUTED, KR, "middle")
d.box(H_X + 16, ROW_B, H_W - 32, ROW_H, PAPER, RULE, 0.9, 6)
d.t(H_X + H_W // 2, ROW_B + 24, "UID 100000 ~ 165535", 13, INK, MONO, "middle", 600)
d.t(H_X + H_W // 2, ROW_B + 48, "위임받은 하위 범위", 13, MUTED, KR, "middle")

# 화살표: 행마다 좌 → 중앙 → 우 (간격 52px)
for y in (ROW_A + ROW_H // 2, ROW_B + ROW_H // 2):
    d.arrow([(C_X + C_W - 14, y), (M_X + 14, y)], MUTED, "ar", 1.3)
    d.arrow([(M_X + M_W - 14, y), (H_X + 14, y)], OK, "ok", 1.4)

# 결론 한 줄
d.t(W // 2, Y0 + MID_H + 28, "호스트 UID 0 매핑 없음 · 호스트 root 파일 수정 차단", 13, WARN, KR, "middle", 600)

# 범례
LEG_Y = Y0 + MID_H + 48
d.legend(LEG_Y, [
    ("RUN 안 UID", INFO),
    ("uid_map 규칙", ACC),
    ("호스트 UID", OK),
    ("보안 결론", WARN),
])

d.save("01-02.uid-mapping.svg")
print("ok gen-01-02.uid-mapping")
