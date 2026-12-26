# 06-01 §3 — Dockerfile(hadolint) 과 Pod YAML(kubesec) 이 실제 값에 따라 통과(exit 0)와 차단(exit 1·2)으로 갈린다.
# 본문 근거: 이 노트 §3 「Hadolint·Kubesec 검사」.
# 검증 근거: Docker 29.8.2 에서 hadolint/hadolint(2.15.1)로 Dockerfile 을, kubesec/kubesec:v2.15.0(--platform linux/amd64)으로 Pod 매니페스트를 스캔해
#            DL3006·DL3045(exit 1)와 score > 0(exit 0)·score ≤ 0(exit 2) 동작을 확인했다.
# 공식 근거: github.com/hadolint/hadolint 2.15.1 README, github.com/controlplaneio/kubesec v2.15.0 README.
# 타입 스펙: type-flowchart — Dockerfile 과 Pod YAML 두 입력이 정적 분석 게이트에서 실제 값에 따라 통과와 차단으로 갈리는 흐름도.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 에서 모든 한글 라벨을 12px(1.30%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 44 + round(w_est)


W, H = 920, 524
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-01 §3",
    "정적 분석 게이트 통과와 차단 흐름",
    "위 경로 A 는 Dockerfile 이 hadolint 검사를 거쳐 info 이상 위반 0건이면 exit 0 으로 docker build 를 진행하고, "
    "info 이상 위반이 있으면 exit 1 로 빌드를 차단하는 분기이다. "
    "아래 경로 B 는 Pod YAML 이 kubesec 검사를 거쳐 score > 0 이면 exit 0 으로 kubectl apply 를 진행하고, "
    "score ≤ 0 이면 exit 2 로 적용을 차단하는 분기이다. critical 이 있어도 합산 score > 0 이면 exit 0 으로 통과한다.",
    "실제 파일의 규칙 위반과 보안 점수에 따라 진행(exit 0)과 CI 차단(exit 1·2)으로 갈립니다",
)

# 시작 Cue
d.t(24, 104, "시작: CI 파이프라인에 Dockerfile · Pod YAML 제출", 12, INFO, KR, "start", 600)


def draw_track(
    zy, zone_title,
    in_title, in_sub, in_sub_mono,
    gate_title, gate_sub, gate_sub_mono, gate_focal,
    pass_title, pass_sub,
    fail_title, fail_sub,
):
    # 구획 테두리
    d.o.append(
        f'<rect x="20" y="{zy}" width="880" height="164" rx="8" '
        f'fill="{SOFT}08" stroke="{SOFT}" stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    d.t(32, zy + 20, zone_title, 12, MUTED, KR, "start", 600)

    ny = zy + 48
    mid_y = ny + 38  # 76 / 2

    # 1 입력 파일 (Oval 느낌 rx=14)
    d.tone(36, ny, 164, 76, INFO, 14, "14", 1.1)
    d.t(118, ny + 30, in_title, 13, INK, KR, "middle", 600)
    d.t(118, ny + 54, in_sub, 11 if in_sub_mono else 12, MUTED, MONO if in_sub_mono else KR)

    # 1 -> 2 화살표 (길이 40px)
    d.arrow([(202, mid_y), (242, mid_y)], MUTED, "ar", 1.5)

    # 2 정적 분석 게이트
    gc = ACC if gate_focal else WARN
    d.tone(244, ny, 204, 76, gc, 6, "14", 1.4 if gate_focal else 1.2)
    d.t(346, ny + 30, gate_title, 13, ACC if gate_focal else INK, KR, "middle", 600)
    d.t(346, ny + 54, gate_sub, 11 if gate_sub_mono else 12, MUTED, MONO if gate_sub_mono else KR)

    # 분기 스템 + 상/하 직각 갈림길
    top_y = zy + 24
    bot_y = zy + 96
    top_mid = top_y + 26
    bot_mid = bot_y + 26

    d.path(f"M 450 {mid_y} L 476 {mid_y}", MUTED, 1.5)
    d.arrow([(476, mid_y), (476, top_mid), (520, top_mid)], OK, "ok", 1.5)
    d.arrow([(476, mid_y), (476, bot_mid), (520, bot_mid)], BAD, "bad", 1.5)

    # 3 통과 박스
    d.tone(522, top_y, 362, 52, OK, 6, "14", 1.2)
    d.t(536, top_y + 22, pass_title, 12, OK, KR, "start", 600)
    d.t(536, top_y + 42, pass_sub, 12, INK, KR, "start")

    # 3 차단 박스
    d.tone(522, bot_y, 362, 52, BAD, 6, "14", 1.2)
    d.t(536, bot_y + 22, fail_title, 12, BAD, KR, "start", 600)
    d.t(536, bot_y + 42, fail_sub, 12, MUTED, KR, "start")


# 경로 A: Dockerfile -> hadolint
draw_track(
    116, "경로 A · Dockerfile 빌드 전 검사",
    "1a Dockerfile", "FROM · COPY · RUN", True,
    "2a hadolint 검사", "AST · ShellCheck 규칙", False, False,
    "3a-1 통과 · info 이상 0건 (exit 0)", "docker build → 이미지 생성",
    "3a-2 차단 · info 이상 위반 (exit 1)", "예: DL3006(태그 누락)·DL3045 · 기준 조정",
)

# 경로 B: Pod YAML -> kubesec (score 0 도 exit 2 차단 핵심 강조에 focal ACC)
draw_track(
    296, "경로 B · Pod YAML 적용 전 검사",
    "1b Pod YAML", "securityContext · 자원", False,
    "2b kubesec 검사", "passed · critical · advise", True, True,
    "3b-1 통과 · score > 0 (exit 0)", "kubectl apply → 파드 배포",
    "3b-2 차단 · score ≤ 0 (exit 2)", "score 0 차단 · critical 단독 미차단",
)

LEG_Y = 476
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("입력 파일", INFO),
    ("린트 게이트", WARN),
    ("점수 게이트", ACC),
    ("통과(exit 0)", OK),
    ("차단(exit 1·2)", BAD),
])

d.save("06-01.static-analysis-gates.svg")
