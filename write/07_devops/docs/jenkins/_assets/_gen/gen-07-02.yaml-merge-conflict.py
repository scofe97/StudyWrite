# 타입 스펙: type-flowchart
# 07-02 §2 다중 YAML 파일 합성 시 키 중복, 값 타입, 병합 전략 분기 흐름
"""07-02 다중 YAML 합성과 충돌 전략 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-02.yaml-merge-conflict.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 556
d = D(
    W,
    H,
    "JENKINS · JCASC YAML MERGE STRATEGY",
    "다중 YAML 합성과 충돌 전략 분기",
    "두 JCasC YAML 파일을 합성할 때 키 중복 여부, 값 타입(스칼라 대 리스트 시퀀스), 병합 전략(errorOnConflict 대 override)에 따라 결과가 갈리는 흐름",
    lead="스칼라 중복만 errorOnConflict 가 막으며, 리스트 시퀀스는 두 전략 모두 addAll 로 이어 붙입니다",
)


def diamond(cx, cy, rx, ry, fill=PAPER2, stroke=MUTED, sw=1.2):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# ── Arrows (orthogonal only, drawn before shapes) ────────────────────────────
# Start -> Decision 1
d.arrow([(284, 180), (344, 180)], INFO, "info", 1.4)

# Decision 1 -> Outcome 1 (No conflict)
d.arrow([(580, 180), (664, 180)], OK, "ok", 1.4)
d.t(622, 168, "아니오", 13, OK, KR, weight=600)

# Decision 1 -> Decision 2 (Duplicate key)
d.arrow([(464, 220), (464, 264)], MUTED, "ar", 1.4)
d.t(474, 246, "예", 13, MUTED, KR, "start", 600)

# Decision 2 -> Outcome 2 (Sequence/List -> addAll)
d.arrow([(580, 308), (664, 308)], WARN, "warn", 1.4)
d.t(622, 296, "리스트", 13, WARN, KR, weight=600)

# Decision 2 -> Decision 3 (Scalar -> Strategy)
d.arrow([(464, 348), (464, 392)], ACC, "acc", 1.5)
d.t(474, 374, "스칼라", 13, ACC, KR, "start", 600)

# Decision 3 -> Outcome 3 (errorOnConflict -> Exception)
d.arrow([(332, 436), (280, 436)], BAD, "bad", 1.5)
d.t(306, 424, "기본", 13, BAD, KR, weight=600)

# Decision 3 -> Outcome 4 (override -> Later file wins)
d.arrow([(596, 436), (664, 436)], INFO, "info", 1.5)
d.t(630, 424, "override", 11, INFO, MONO, weight=600)

# ── Start / Input Box (Oval-cornered start block) ────────────────────────────
d.box(24, 92, 260, 176, PAPER2, INFO, 1.2, 16)
d.t(154, 117, "시작: 다중 YAML 로드", 13, INK, KR, weight=600)
d.t(40, 139, "01-base.yaml (경로 사전순 1)", 11, INFO, MONO, "start")
d.t(40, 156, "jenkins.numExecutors: 0", 10.5, MUTED, MONO, "start")
d.t(40, 172, "unclassified.globalLibraries", 10.5, MUTED, MONO, "start")
d.t(52, 187, ".libraries: [lib-a]", 10.5, MUTED, MONO, "start")
d.t(40, 209, "02-team.yaml (경로 사전순 2)", 11, INFO, MONO, "start")
d.t(40, 226, "jenkins.numExecutors: 2", 10.5, MUTED, MONO, "start")
d.t(40, 242, "unclassified.globalLibraries", 10.5, MUTED, MONO, "start")
d.t(52, 257, ".libraries: [lib-b]", 10.5, MUTED, MONO, "start")

# ── Decision Diamonds ────────────────────────────────────────────────────────
diamond(464, 180, 116, 40, PAPER2, MUTED, 1.2)
d.t(464, 184, "같은 경로 키 중복?", 13, INK, KR, weight=600)

diamond(464, 308, 116, 40, PAPER2, MUTED, 1.2)
d.t(464, 302, "값 타입이", 13, MUTED, KR)
d.t(464, 322, "스칼라 vs 리스트?", 13, INK, KR, weight=600)

# Focal diamond: CASC_MERGE_STRATEGY
diamond(464, 436, 132, 44, f"{ACC}14", ACC, 1.4)
d.t(464, 430, "CASC_MERGE_STRATEGY?", 11, ACC, MONO, weight=600)
d.t(464, 448, "numExecutors: 0 vs 2", 11, INK, MONO)

# ── Terminal Outcome Ovals (rx=20) ───────────────────────────────────────────
d.box(668, 144, 268, 72, PAPER2, OK, 1.2, 20)
d.t(802, 172, "1 그대로 병합 (통과)", 13, OK, KR, weight=600)
d.t(802, 196, "비중복 키 · 하위 맵 결합", 13, MUTED, KR)

d.box(668, 262, 268, 92, PAPER2, WARN, 1.2, 20)
d.t(802, 286, "2 시퀀스 addAll 이어 붙임", 13, WARN, KR, weight=600)
d.t(802, 307, "unclassified.globalLibraries", 10.5, INK, MONO)
d.t(802, 323, ".libraries: [lib-a, lib-b]", 10.5, INK, MONO)
d.t(802, 343, "두 전략 모두 예외 없이 결합", 13, MUTED, KR)

d.box(24, 396, 252, 80, PAPER2, BAD, 1.2, 20)
d.t(150, 422, "3 ConfiguratorConflictException", 11, BAD, MONO, weight=600)
d.t(150, 444, "errorOnConflict 기본 전략", 11, MUTED, MONO)
d.t(150, 464, "합성 중단 · 기동/reload 실패", 13, INK, KR)

d.box(668, 396, 268, 80, PAPER2, INFO, 1.2, 20)
d.t(802, 422, "4 뒤 파일 값 덮어씀 (2)", 13, INFO, KR, weight=600)
d.t(802, 444, "numExecutors: 0 → 2", 11, INK, MONO)
d.t(802, 464, "경로 사전순 뒤 파일이 승리", 13, MUTED, KR)

# ── Legend ───────────────────────────────────────────────────────────────────
d.legend(
    504,
    [
        ("정상 병합", OK),
        ("순서 의존(addAll)", WARN),
        ("스칼라 충돌 중단", BAD),
        ("override 덮어쓰기", INFO),
        ("전략 분기", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-02.yaml-merge-conflict.svg"
d.save(str(out_path))
print("saved", out_path)
