# 타입 스펙: type-process
# 01-03.chapter-overview — 두 문제에서 세 분류 축, 6종 빌더 비교와 환경별 선택·분업 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER2, KR, MONO

W, H = 960, 468

d = D(W, H, "CONTAINER · 01-03 OVERVIEW",
      "이미지 빌더 선정과 아키텍처 흐름",
      "두 문제에서 세 분류 축과 6종 빌더 지형을 거쳐 환경별 선택과 분업에 이르는 4단계 흐름",
      lead="문제 정의에서 세 분류 축과 도구 지형을 거쳐 환경별 선택과 분업에 이르는 4단계 흐름")

col_w = 212
gap = 28
start_x = 16
panel_y = 116
panel_h = 276
inner_pad = 10
inner_w = col_w - inner_pad * 2
mid_y = panel_y + panel_h // 2

# 단계별 데이터: (제목, 색, [(카드제목, 줄1, 줄2_또는_None), ...])
cols = [
    ("1단계 · 문제 정의", WARN, [
        ("데몬 권한 상승", "소켓 공유 시 호스트 장악", "특권 컨테이너 위험"),
        ("비특권 환경 제약", "마운트 · chroot 제한", "user namespace 필요"),
    ]),
    ("2단계 · 세 분류 축", INFO, [
        ("축 1 · 데몬 유무", "상주 · 임시 · 무데몬", None),
        ("축 2 · 기본 실행 권한", "root · rootless · PSS", None),
        ("축 3 · Dockerfile 유무", "범용 셸 · 소스 감지", None),
    ]),
    ("3단계 · 도구 지형", ACC, [
        ("Dockerfile 기반 4종", "Docker · BuildKit", "Buildah · Kaniko(보관)"),
        ("Dockerfile 없는 2종", "Jib (JVM 플러그인)", "Buildpacks · kpack"),
    ]),
    ("4단계 · 선택과 분업", OK, [
        ("환경별 빌더 선택", "VM · Pod · 보안 정책", "언어 · Dockerfile 유무"),
        ("오케스트레이터 분업", "빌더: OCI 이미지 생성", "조율 · 스캔 · 서명 분리"),
    ]),
]

for idx, (hdr, color, cards) in enumerate(cols):
    x = start_x + idx * (col_w + gap)
    cx = x + col_w // 2
    d.t(cx, panel_y - 12, hdr, 14, color if idx == 2 else MUTED, KR, "middle", 600)

    # 단계 컨테이너 패널 (3단계 focal 강조)
    if idx == 2:
        d.box(x, panel_y, col_w, panel_h, fill=PAPER2, stroke=ACC, sw=1.4, r=8)
    else:
        d.box(x, panel_y, col_w, panel_h, fill=PAPER2, stroke=RULE, sw=0.9, r=8)

    ix = x + inner_pad
    if len(cards) == 2:
        card_h, card_gap = 112, 16
        y0 = panel_y + 18
        for j, (t0, t1, t2) in enumerate(cards):
            cy_top = y0 + j * (card_h + card_gap)
            op = "16" if idx == 2 else "12"
            sw = 1.3 if idx == 2 else 1.1
            d.tone(ix, cy_top, inner_w, card_h, color, 6, op, sw)
            d.t(cx, cy_top + 32, t0, 14, color, KR, "middle", 600)
            d.t(cx, cy_top + 62, t1, 13, INK, KR, "middle")
            if t2:
                d.t(cx, cy_top + 88, t2, 13, MUTED, KR, "middle")
    else:
        card_h, card_gap = 72, 12
        y0 = panel_y + 18
        for j, (t0, t1, _) in enumerate(cards):
            cy_top = y0 + j * (card_h + card_gap)
            d.tone(ix, cy_top, inner_w, card_h, color, 6, "12", 1.1)
            d.t(cx, cy_top + 28, t0, 13, color, KR, "middle", 600)
            d.t(cx, cy_top + 54, t1, 13, INK, KR, "middle")

    # 열 단위 단일 화살표 (행간 가짜 인과 제거)
    if idx < len(cols) - 1:
        ax1 = x + col_w + 2
        ax2 = x + col_w + gap - 2
        d.arrow([(ax1, mid_y), (ax2, mid_y)], MUTED, "ar", 1.4)

# 범례
LEG_Y = 416
d.legend(LEG_Y, [
    ("문제 정의", WARN),
    ("세 분류 축", INFO),
    ("도구 지형", ACC),
    ("선택과 분업", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-03.chapter-overview.svg")
d.save(out_path)
print("ok gen-01-03.chapter-overview")
