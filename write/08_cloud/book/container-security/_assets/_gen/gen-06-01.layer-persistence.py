# 타입 스펙: type-layers — Dockerfile 세 줄이 쌓은 L1~L3 레이어 스택. L1~L3 전체가 OverlayFS로 병합될 때 실행 컨테이너 시야(파일 없음)와 L2 tar 직접 추출(top-secret 노출), 별도 출처인 config JSON .history 노출을 대조한다. focal 은 L2.
# 사실 출처: 노트 §4(Dockerfile 3줄, .wh.password.txt, OverlayFS L1~L3 병합 시야 ls 실패, docker save + tar -xOf $LAYER2 + 별도 출처 config JSON jq .history 노출).
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 536


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """W=920 에서 kr-ratio 100% 확보를 위해 lead·legend 를 12px 로 상향한 지역 서브클래스."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)


d = D12(
    W, H, "LAYERS · 06-01 §4",
    "RUN rm은 .wh.* 가림 표시만 추가해 하위 층 원본이 그대로 남습니다",
    "L1(FROM alpine:3.20), L2(RUN echo top-secret > /password.txt), L3(RUN rm /password.txt)가 독립 tar로 쌓인다. "
    "L1~L3 세 층을 합친 OverlayFS 병합 시야에서는 L3의 .wh.password.txt가 L2를 가려 docker run --rm sensitive ls /password.txt가 실패하지만, "
    "docker save로 L2 tar($LAYER2)를 열면 top-secret이 나오고 별도 출처인 config JSON의 .history에서도 명령이 노출된다.",
    lead="왼쪽은 불변 레이어 3장(L1~L3)이고, 오른쪽은 병합 시야·L2 tar 추출·별도 config .history 결과를 대조합니다.",
)

# 왼쪽 전체 병합 범위 프레임 (L1+L2+L3)
d.o.append(f'<rect x="20" y="100" width="484" height="364" rx="8" fill="#12171F" stroke="{WARN}" stroke-opacity="0.55" stroke-width="1.1" stroke-dasharray="5 4"/>')
d.t(36, 122, "OverlayFS 병합 대상 — 레이어 3장 (L1~L3)", 12, WARN, KR, "start", 600)

SX, SW = 32, 460
LH, STRIDE = 96, 108
LY = [136, 136 + STRIDE, 136 + 2 * STRIDE]  # 136, 244, 352
RX, RW = 628, 268

LAYERS = [
    ("L3", "RUN rm /password.txt", "tar: .wh.password.txt (0 B)", "whiteout 가림 표시 · L2 미변경", WARN, False),
    ("L2", 'RUN echo "top-secret" > /password.txt', 'tar: password.txt ("top-secret")', "불변 레이어에 원본 파일 그대로 잔존", ACC, True),
    ("L1", "FROM alpine:3.20", "tar: bin/ · etc/ · usr/", "베이스 배포판 루트 파일시스템", INFO, False),
]

for (idx, cmd, entry, note, c, focal), y in zip(LAYERS, LY):
    fit(cmd, 13, SW - 72)
    fit(entry, 12, SW - 72)
    fit(note, 12, SW - 72)
    d.tone(SX, y, SW, LH, c, 6, "1A" if focal else "12", 1.6 if focal else 1.1)
    d.t(SX + 16, y + 28, idx, 13, c, MONO, "start", 600)
    d.t(SX + 52, y + 28, cmd, 13, c, MONO, "start", 600)
    d.t(SX + 52, y + 54, entry, 12, INK, MONO, "start")
    d.t(SX + 52, y + 78, note, 12, MUTED, KR, "start")

# 오른쪽 결과 1: 실행 컨테이너 병합 시야 (세 층 L1+L2+L3 합산)
d.tone(RX, LY[0], RW, LH, WARN, 6, "12", 1.1)
d.t(RX + 14, LY[0] + 22, "실행 컨테이너 시야", 13, WARN, KR, "start", 600)
fit("docker run --rm sensitive \\", 12, RW - 24)
d.t(RX + 14, LY[0] + 44, "docker run --rm sensitive \\", 12, INK, MONO, "start")
d.t(RX + 28, LY[0] + 64, "ls /password.txt", 12, INK, MONO, "start")
d.t(RX + 14, LY[0] + 84, "No such file or directory", 12, WARN, MONO, "start")

d.arrow([(508, LY[0] + LH / 2), (RX - 4, LY[0] + LH / 2)], WARN, "warn", 1.4)
d.t((508 + RX) / 2, LY[0] + LH / 2 - 12, "OverlayFS 병합", 12, WARN, KR, "middle", 600)
d.t((508 + RX) / 2, LY[0] + LH / 2 + 18, "L1 + L2 + L3", 12, MUTED, MONO, "middle")

# 오른쪽 결과 2: 아카이브 직접 분해 (L2 tar)
d.tone(RX, LY[1], RW, LH, BAD, 6, "14", 1.2)
d.t(RX + 14, LY[1] + 24, "L2 tar 직접 추출 노출", 13, BAD, KR, "start", 600)
d.t(RX + 14, LY[1] + 50, "tar -xOf $LAYER2 password.txt", 12, INK, MONO, "start")
d.t(RX + 14, LY[1] + 78, "→ top-secret (원본 잔존)", 12, BAD, KR, "start", 600)

d.arrow([(SX + SW + 4, LY[1] + LH / 2), (RX - 4, LY[1] + LH / 2)], BAD, "bad", 1.4)
d.t((SX + SW + RX) / 2, LY[1] + LH / 2 - 12, "L2 tar 추출", 12, BAD, KR, "middle", 600)
d.t((SX + SW + RX) / 2, LY[1] + LH / 2 + 18, "docker save 해제", 12, MUTED, KR, "middle")

# 오른쪽 하단 별도 출처 상자: config JSON .history
d.box(RX, LY[2], RW, LH, PAPER2, BAD, 1.0, 6)
d.t(RX + 14, LY[2] + 24, "별도 출처: config .history", 13, INK, KR, "start", 600)
fit("jq '.history[].created_by' $CFG", 12, RW - 24)
d.t(RX + 14, LY[2] + 50, "jq '.history[].created_by' $CFG", 12, INK, MONO, "start")
d.t(RX + 14, LY[2] + 78, "RUN 명령 평문 잔존 (ls 부재≠삭제)", 12, MUTED, KR, "start")

d.legend(484, [("베이스 층", INFO), ("whiteout · 병합", WARN), ("원본 잔존 (핵심)", ACC), ("추출·이력 노출", BAD)])
d.save(str(ASSETS / "06-01.layer-persistence.svg"))
print("ok 06-01 layer-persistence")
