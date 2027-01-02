---
title: 결정적 에이전트 하네스
tags: [moc, ai, agent-harness, agents-md, hooks, guardrails, loop-engineering]
status: draft
related:
  - ../README.md
  - ../../ai-keywords.md
  - ../claude-code/04-01.Hooks.md
  - ../claude-code/02-02.Memory.md
updated: 2027-01-01
---

# 결정적 에이전트 하네스

---

> 여러 AI 코딩 에이전트가 공존하는 저장소에서 자연어 규칙 탈락을 막는 계층형 지침과 결정적 가드레일 설계를 정리합니다. 아울러 에이전트 실행 샌드박스 격리와 MCP·LLM 이그레스 게이트웨이 경계도 함께 다룹니다.

## 번호별 주제

> 번호는 주제 묶음이며, 개별 제품 훅 이벤트 스키마와 메모리 탐색 규칙은 인접 정본으로 위임합니다.

- 01 — 결정적 에이전트 하네스·`AGENTS.md`·공유 훅·자기 교정 루프
  - [01-01 AGENTS.md와 공유 훅](01-01.AGENTS.md%EC%99%80%20%EA%B3%B5%EC%9C%A0%20%ED%9B%85%C2%B7%EA%B2%B0%EC%A0%95%EC%A0%81%20%EA%B0%80%EB%93%9C%EB%A0%88%EC%9D%BC%20%EC%84%A4%EA%B3%84.md) — 강제 4단계 위계, 근접 우선 병합, `stop_hook_active` 가드, 불변 계약
  - [01-02 AI Native 인프라 탐색·자기 교정 루프](01-02.AI%20Native%20인프라%20탐색·자기%20교정%20루프.md) — 4원칙, 루브릭·자기 교정, `worktree` 병렬·무인 제약, 개선 루프
- 02 — 에이전트 실행 샌드박스 격리와 MCP·LLM 이그레스 게이트웨이
  - [02-01 Agent Sandbox·agentgateway 격리·게이트웨이 경계](02-01.Agent%20Sandbox%C2%B7agentgateway%20%EA%B2%A9%EB%A6%AC%C2%B7%EA%B2%8C%EC%9D%B4%ED%8A%B8%EC%9B%A8%EC%9D%B4%20%EA%B2%BD%EA%B3%84.md) — 샌드박스 수명주기, MCP 도구 통제·자격증명 브로커링, 이그레스 봉쇄



## 관련 문서

> 이 폴더가 기대고 이어지는 인접 정본입니다.

- [Claude Code Hooks](../claude-code/04-01.Hooks.md) — Claude Code 개별 훅 이벤트와 설정 스키마 정본입니다.
- [Claude Code Memory](../claude-code/02-02.Memory.md) — `CLAUDE.md` 계층 탐색과 메모리 규칙 정본입니다.
- [AI 개발 키워드](../../ai-keywords.md) — 4·5·7·8단계 에이전트 루프·개발 환경·가드레일·개선 루프 키워드 매핑입니다.
- [10_AI docs MOC](../README.md) — `10_AI/docs/` 하위 폴더 전체 지도입니다.
