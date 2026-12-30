"""llm-d P/D 분리 라우팅 2회 선택 및 NIXL KV 전송 시퀀스 (v1.1 disagg-profile-handler 기준)."""
# 타입 스펙: type-sequence
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

def is_kr(s):
    return any('가' <= ch <= '힣' for ch in str(s))

class KrSeq(Seq):
    """한글 라벨은 KR 스택 13px+, 영문 식별자는 MONO 스택으로 갈라 그린다."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # async open arrowhead (type-sequence 규약)
        idx = next(i for i, line in enumerate(self.o) if line == '</defs>')
        self.o.insert(idx, f'<marker id="arrow-open" viewBox="0 0 8 6" refX="7" refY="3" markerWidth="7.5" markerHeight="6" orient="auto"><polyline points="0 0, 7 3, 0 6" fill="none" stroke="{MUTED}" stroke-width="1.2"/></marker>')

    def lanes(self, names, y0=104, lane_w=176):
        self.LX = {}
        n = len(names)
        span = (self.w - 48 - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 48 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 21, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 40, sub, 11, MUTED, MONO, "middle")
        self.lane_top = y0 + 48
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(f'<rect x="{x-4}" y="{y1}" width="8" height="{y2-y1}" fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>')

    def msg_kr(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sw=1.5):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1+6*d} {y} L {x2-7*d} {y}", c, sw, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        sz = 13 if is_kr(label) else 11
        fam = KR if is_kr(label) else MONO
        tw = len(label) * (13 if is_kr(label) else 7) + 12
        self.o.append(f'<rect x="{mx-tw/2}" y="{y-22}" width="{tw}" height="17" rx="2" fill="{PAPER}"/>')
        self.t(mx, y - 9, label, sz, c, fam, "middle", 600)
        if sub:
            ssz = 13 if is_kr(sub) else 11
            sfam = KR if is_kr(sub) else MONO
            stw = len(sub) * (12.5 if is_kr(sub) else 6.8) + 10
            self.o.append(f'<rect x="{mx-stw/2}" y="{y+5}" width="{stw}" height="17" rx="2" fill="{PAPER}"/>')
            self.t(mx, y + 18, sub, ssz, MUTED, sfam, "middle")

    def self_kr(self, a, label, y, c=MUTED, sub=None):
        x = self.LX[a]
        self.path(f"M {x+6} {y-10} L {x+52} {y-10} L {x+52} {y+10} L {x+7} {y+10}", c, 1.4, m="ar")
        tw = len(label) * 13 + 8
        self.o.append(f'<rect x="{x+58}" y="{y-15}" width="{tw}" height="18" rx="2" fill="{PAPER}"/>')
        self.t(x + 62, y - 1, label, 13, c, KR if is_kr(label) else MONO, "start", 600)
        if sub:
            stw = len(sub) * 12 + 8
            self.o.append(f'<rect x="{x+58}" y="{y+4}" width="{stw}" height="17" rx="2" fill="{PAPER}"/>')
            self.t(x + 62, y + 17, sub, 13 if is_kr(sub) else 11, MUTED, KR if is_kr(sub) else MONO, "start")

W, H = 960, 672
s = KrSeq(
    W, H,
    "LLM-D V1.1 · P/D DISAGGREGATION SEQUENCE",
    "단일 InferencePool 내 P/D 분리 라우팅 시퀀스",
    "Envoy Gateway가 EPP의 disagg-profile-handler로 Decode와 Prefill 파드를 고른 뒤 Decode 파드 사이드카가 Prefill과 NIXL KV 전송을 조율하고, 백그라운드에서는 ZMQ KV 블록 이벤트가 비동기로 발행되는 순서",
    lead="EPP가 Decode 파드를 먼저 고른 뒤 캐시 미스 구간이 크면 Prefill 파드를 함께 지정하고, NIXL로 KV 블록을 당겨옵니다",
)

s.lanes([
    ("Envoy 게이트웨이", "HTTPRoute · ext_proc"),
    ("EPP 라우터", "disagg-profile-handler"),
    ("Prefill 파드", "llm-d.ai/role=prefill"),
    ("Decode 파드", "role=decode + Sidecar"),
], y0=100, lane_w=176)

s.rails(598)

# Activation bars
s.act("Envoy 게이트웨이", 240, 574)
s.act("EPP 라우터", 244, 344)
s.act("Decode 파드", 394, 574)
s.act("Prefill 파드", 442, 508)

# 백그라운드 비동기 ZMQ 이벤트 (순번 제외, 점선 열린 화살촉)
s.o.append(f'<rect x="336" y="158" width="336" height="40" rx="4" fill="{INK}08" stroke="{INK}33" stroke-width="0.9" stroke-dasharray="4 3"/>')
s.msg_kr("Prefill 파드", "EPP 라우터", "ZMQ KV 블록 이벤트", 184, MUTED, mk="arrow-open", dash="4 3", sw=1.2)

# 시작 요청 표지 (1번 메시지 마스크와 충분히 이격)
s.t(s.LX["Envoy 게이트웨이"], 220, "시작: POST 요청", 13, INFO, KR, "middle", 600)

# 1: Envoy -> EPP (ext_proc 메타데이터 전달)
s.msg_kr("Envoy 게이트웨이", "EPP 라우터", "1 ext_proc 질의", 252, INFO, mk="info")

# 2: EPP 자체 판단 (Decode 먼저 선택 -> 캐시 부족 시 Prefill 추가 선택)
s.self_kr("EPP 라우터", "2 D 선택 후 P 지정", 292, ACC, sub="Filter-Score-Pick")

# 3: EPP -> Envoy (P/D 쌍 반환, x-llm-d-prefiller-host-port)
s.msg_kr("EPP 라우터", "Envoy 게이트웨이", "3 P·D 엔드포인트 반환", 336, ACC, mk="acc", dash="4 3", sub="x-llm-d-prefiller-host-port")

# 4: Envoy -> Decode 파드 사이드카 (요청 전달)
s.msg_kr("Envoy 게이트웨이", "Decode 파드", "4 Decode 사이드카 전달", 398, OK, mk="ok")

# 5: Decode 사이드카 -> Prefill 파드 (KV 생성 지시)
s.msg_kr("Decode 파드", "Prefill 파드", "5 프롬프트 · KV 생성", 446, OK, mk="ok", sub="max_tokens=1")

# 6: Prefill -> Decode (NIXL KV 블록 전송 / 당겨오기)
s.msg_kr("Prefill 파드", "Decode 파드", "6 NIXL KV 블록 전송", 504, WARN, mk="warn", dash="4 3", sub="RDMA 권장 · TCP 가능")

# 7: Decode -> Envoy (헤드라인 응답)
s.msg_kr("Decode 파드", "Envoy 게이트웨이", "7 토큰 스트리밍 응답", 564, ACC, mk="acc", dash="4 3", sw=1.7)

# 범례 (바닥 여유 >= 24px)
s.legend(622, [
    ("요청 진입", INFO),
    ("EPP 결정 · 응답", ACC),
    ("추론 전달", OK),
    ("NIXL 전송", WARN),
])

s.save(str(_HERE.parent / "01-02.pd-routing-sequence.svg"))
