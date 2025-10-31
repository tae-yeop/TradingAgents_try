# TradingAgents 아키텍처 분석 및 실행 흐름 문서

## 📋 목차
1. [시스템 개요](#시스템-개요)
2. [아키텍처 구조](#아키텍처-구조)
3. [실행 흐름 상세](#실행-흐름-상세)
4. [데이터 플로우](#데이터-플로우)
5. [입출력 명세](#입출력-명세)
6. [향후 개발 참고사항](#향후-개발-참고사항)

---

## 🎯 시스템 개요

**TradingAgents**는 Multi-Agent LLM 기반 금융 트레이딩 프레임워크입니다. 여러 개의 전문화된 AI 에이전트들이 협업하여 주식 투자 결정을 내리는 시스템입니다.

### 핵심 특징
- **Multi-Agent 협업**: 분석가, 리서처, 트레이더, 리스크 매니저 등 역할별 에이전트
- **LangGraph 기반**: 복잡한 워크플로우를 DAG로 구조화
- **데이터 소스 추상화**: 여러 벤더(Alpha Vantage, yfinance, OpenAI 등)를 유연하게 전환
- **메모리 기반 학습**: 과거 결정에 대한 반성을 통한 지속적 개선

### 기술 스택
- **LLM Provider**: OpenAI, Anthropic, Google Gemini 지원
- **Framework**: LangChain, LangGraph
- **Data Sources**: Alpha Vantage, Yahoo Finance, OpenAI, Google News
- **UI**: Rich library 기반 터미널 UI

---

## 🏗️ 아키텍처 구조

### 전체 시스템 다이어그램

```
┌─────────────────────────────────────────────────────────────┐
│                    사용자 인터페이스                           │
│  ┌──────────────┐              ┌─────────────────────────┐  │
│  │  main.py     │              │  cli/main.py            │  │
│  │  (간단실행)   │              │  (대화형 Rich UI)        │  │
│  └──────────────┘              └─────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              TradingAgentsGraph (메인 오케스트레이터)         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • LLM 초기화 (deep_thinking_llm, quick_thinking_llm)│   │
│  │  • 메모리 관리 (bull, bear, trader, judge, risk)     │   │
│  │  • 그래프 설정 및 컴파일                              │   │
│  │  • propagate() - 분석 실행                           │   │
│  │  • reflect_and_remember() - 학습                     │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Workflow                        │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │           1. Analyst Team (분석가 팀)               │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │ Market Analyst → tools → msg clear            │ │    │
│  │  │ Social Analyst → tools → msg clear            │ │    │
│  │  │ News Analyst → tools → msg clear              │ │    │
│  │  │ Fundamentals Analyst → tools → msg clear      │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │           2. Research Team (리서치 팀)              │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │ Bull Researcher ↔ Bear Researcher (토론)      │ │    │
│  │  │            ↓                                  │ │    │
│  │  │ Research Manager (최종 투자 방향 결정)         │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │           3. Trading Team (트레이딩 팀)             │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │ Trader (구체적 투자 계획 수립)                 │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │        4. Risk Management Team (리스크 관리 팀)     │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │ Risky Analyst → Safe Analyst → Neutral       │ │    │
│  │  │      ↑                            ↓           │ │    │
│  │  │      └────────────────────────────┘           │ │    │
│  │  │            ↓                                  │ │    │
│  │  │ Risk Judge (최종 거래 결정: BUY/HOLD/SELL)    │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Interface Layer                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Vendor Router (interface.py)                      │    │
│  │  • Primary vendor → Fallback vendor 메커니즘       │    │
│  │  • Rate limit 처리                                 │    │
│  │  • 4개 데이터 카테고리 관리                         │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│           ┌───────────────┼───────────────┐                │
│           ▼               ▼               ▼                │
│  ┌──────────────┐ ┌─────────────┐ ┌────────────┐         │
│  │ Alpha Vantage│ │  yfinance   │ │   OpenAI   │ ...     │
│  └──────────────┘ └─────────────┘ └────────────┘         │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                        출력                                  │
│  • results/{ticker}/{date}/reports/*.md (7개 리포트)        │
│  • results/{ticker}/{date}/message_tool.log                 │
│  • 최종 결정: BUY / HOLD / SELL                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 실행 흐름 상세

### Phase 1: 초기화 및 설정

```python
# main.py 또는 cli/main.py
config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"

# TradingAgentsGraph 인스턴스 생성
ta = TradingAgentsGraph(
    selected_analysts=["market", "social", "news", "fundamentals"],
    debug=True,
    config=config
)
```

**입력 파라미터:**
- `ticker`: 주식 심볼 (예: "LITM", "NVDA")
- `trade_date`: 분석 날짜 (예: "2025-10-11")
- `selected_analysts`: 사용할 분석가 목록
- `config`: 설정 딕셔너리
  - `deep_think_llm`: 복잡한 추론용 LLM 모델
  - `quick_think_llm`: 빠른 분석용 LLM 모델
  - `max_debate_rounds`: Bull/Bear 토론 라운드 수
  - `data_vendors`: 각 데이터 카테고리별 벤더 설정

### Phase 2: Analyst Team (분석가 팀)

각 분석가는 순차적으로 실행되며, 다음 패턴을 따릅니다:

```python
Analyst → [Tool Calls?] → Tools Node → Analyst (반복)
                      → No Tool Calls → Msg Clear → Next Analyst
```

#### 2.1 Market Analyst
**역할:** 기술적 지표 분석

**Tool Calls:**
```python
get_stock_data(symbol="LITM", start_date="2023-10-01", end_date="2025-10-11")
get_indicators(symbol="LITM", indicator="close_10_ema", curr_date="2025-10-11")
get_indicators(symbol="LITM", indicator="rsi", curr_date="2025-10-11")
get_indicators(symbol="LITM", indicator="macd", curr_date="2025-10-11")
# ... 최대 8개 지표
```

**출력:** `market_report`
- 각 지표의 현재 값
- 트렌드 분석
- 매수/매도 신호 해석
- 최종 제안: HOLD/BUY/SELL

**실제 예시 (LITM, 2025-10-11):**
```markdown
### LITM Market Analysis Report
- 10 EMA: 4.618 (단기 약세)
- RSI: 51.54 (중립)
- MACD: 0.1806 (잠재적 강세 모멘텀)
- Bollinger Bands: 중간 밴드 근처 (횡보 구간)
→ FINAL TRANSACTION PROPOSAL: **HOLD**
```

#### 2.2 Social Analyst
**역할:** 소셜 미디어 감성 분석

**Tool Calls:**
```python
get_news(ticker="LITM", start_date="2025-10-04", end_date="2025-10-11")
```

**출력:** `sentiment_report`

#### 2.3 News Analyst
**역할:** 뉴스 분석 (회사 특정 + 글로벌)

**Tool Calls:**
```python
get_news(ticker="LITM", start_date="2025-10-04", end_date="2025-10-11")
get_global_news(curr_date="2025-10-11", look_back_days=7)
```

**출력:** `news_report`
- 회사 관련 뉴스
- 거시경제 뉴스
- 영향도 분석

**실제 예시 (LITM, 2025-10-11):**
```markdown
### LITM 뉴스 분석
1. **우라늄 인수 계약** (2025-10-06)
   - Global Uranium and Enrichment Limited 인수
   - 약 $29M 규모
   - 감성 점수: 0.29478 (약간 긍정적)

2. **글로벌 매크로**
   - 미중 무역 긴장 (100% 관세)
   - 유로존 투자자 신뢰 개선
```

#### 2.4 Fundamentals Analyst
**역할:** 재무제표 분석

**Tool Calls:**
```python
get_fundamentals(ticker="LITM", curr_date="2025-10-11")
get_balance_sheet(ticker="LITM", freq="quarterly", curr_date="2025-10-11")
get_cashflow(ticker="LITM", freq="quarterly", curr_date="2025-10-11")
get_income_statement(ticker="LITM", freq="quarterly", curr_date="2025-10-11")
```

**출력:** `fundamentals_report`
- 수익성 지표
- 재무 건전성
- 현금 흐름 분석

### Phase 3: Research Team (리서치 팀)

#### 3.1 Bull Researcher ↔ Bear Researcher
**토론 메커니즘:**
```python
for round in range(max_debate_rounds):
    bull_researcher.argue()  # 낙관적 관점
    bear_researcher.counter()  # 비관적 관점
```

**Bull Researcher 역할:**
- 긍정적 신호 강조
- 성장 가능성 제시
- 매수 근거 제시

**Bear Researcher 역할:**
- 위험 요소 강조
- 재무 불안정성 지적
- 매도/보류 근거 제시

**실제 예시 토론 (LITM):**

**Bull:** "우라늄 인수는 청정 에너지 시장 진입의 전략적 움직임. 미국의 원자력 에너지 추진 정책과 맞물려 장기적 성장 가능성 높음."

**Bear:** "회사는 지속적인 손실 기록. 수익 없음, EBITDA 마이너스. 인수 통합 리스크가 현재의 재무 불안정성을 더 악화시킬 수 있음."

#### 3.2 Research Manager
**역할:** Bull과 Bear의 논쟁을 종합하여 최종 투자 방향 결정

**출력:** `investment_plan`
```markdown
### Research Manager 결정
양측 논쟁을 검토한 결과, Bear의 재무 불안정성 지적이 더 설득력 있음.
인수의 장기적 잠재력은 인정하나, 단기적 위험이 너무 큼.

**추천:** HOLD
```

### Phase 4: Trading Team (트레이딩 팀)

#### Trader
**역할:** Research Manager의 결정을 바탕으로 구체적 거래 계획 수립

**Tool Calls:** 없음 (기존 분석 결과 활용)

**출력:** `trader_investment_plan`
- 진입 시점
- 포지션 크기
- 손절/익절 레벨
- 리스크 관리 전략

### Phase 5: Risk Management Team (리스크 관리 팀)

#### 5.1 Risky Analyst → Safe Analyst → Neutral Analyst
**순환 토론:**
```python
for round in range(max_risk_discuss_rounds):
    risky_analyst.argue()   # 공격적 관점
    safe_analyst.counter()   # 보수적 관점
    neutral_analyst.balance() # 중립적 관점
```

**Risky Analyst:** 높은 수익 기회 강조
**Safe Analyst:** 안정성과 자본 보존 강조
**Neutral Analyst:** 균형잡힌 시각 제공

#### 5.2 Risk Judge (Portfolio Manager)
**역할:** 최종 거래 결정

**출력:** `final_trade_decision`
```markdown
### 최종 결정: HOLD

**근거:**
- 재무 불안정성 (지속적 손실, 수익 없음)
- 인수 통합 리스크
- 거시경제 불확실성 (미중 무역 긴장)
- 기술적 지표 혼재 (명확한 신호 부족)

**다음 단계:**
- 분기 실적 발표 모니터링
- 인수 통합 진행 상황 관찰
- 명확한 수익성 개선 신호 대기
```

---

## 📊 데이터 플로우

### 데이터 소스 아키텍처

```
┌─────────────────────────────────────────────────────┐
│           Data Interface (interface.py)              │
│  ┌───────────────────────────────────────────────┐  │
│  │  Route To Vendor Logic                        │  │
│  │  • Primary vendor 설정                        │  │
│  │  • Fallback chain: vendor1 → vendor2 → ...   │  │
│  │  • Rate limit 자동 처리                       │  │
│  │  • Error handling & retry                     │  │
│  └───────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┼────────────┬──────────────┐
        ▼            ▼            ▼              ▼
┌─────────────┐ ┌──────────┐ ┌─────────┐ ┌──────────┐
│Alpha Vantage│ │ yfinance │ │ OpenAI  │ │  Google  │
│  (API)      │ │  (Free)  │ │  (LLM)  │ │  (News)  │
└─────────────┘ └──────────┘ └─────────┘ └──────────┘
```

### 4개 데이터 카테고리

#### 1. Core Stock APIs (주가 데이터)
```python
get_stock_data(symbol, start_date, end_date)
```
- **Vendors:** alpha_vantage, yfinance, local
- **출력:** CSV 형식 OHLCV 데이터

#### 2. Technical Indicators (기술적 지표)
```python
get_indicators(symbol, indicator, curr_date)
```
- **Vendors:** alpha_vantage, yfinance, local
- **지표 종류:**
  - Moving Averages: close_10_ema, close_50_sma, close_200_sma
  - MACD: macd, macds, macdh
  - Momentum: rsi
  - Volatility: boll, boll_ub, boll_lb, atr
  - Volume: vwma

#### 3. Fundamental Data (재무 데이터)
```python
get_fundamentals(ticker, curr_date)
get_balance_sheet(ticker, freq, curr_date)
get_cashflow(ticker, freq, curr_date)
get_income_statement(ticker, freq, curr_date)
```
- **Vendors:** alpha_vantage, openai, yfinance, local

#### 4. News Data (뉴스 데이터)
```python
get_news(ticker, start_date, end_date)
get_global_news(curr_date, look_back_days)
get_insider_sentiment(symbol)
get_insider_transactions(symbol)
```
- **Vendors:** alpha_vantage, openai, google, local

### Fallback 메커니즘 예시

```python
# config에서 설정
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "alpha_vantage",  # Primary
    "news_data": "alpha_vantage",         # Primary
}

# 실행 시
try:
    result = alpha_vantage_fundamentals(...)
except AlphaVantageRateLimitError:
    # 자동으로 fallback
    result = openai_fundamentals(...)
```

---

## 📥📤 입출력 명세

### 입력 (Input)

**CLI 실행 시 사용자 선택 항목:**

1. **Ticker Symbol** (예: LITM, NVDA, SPY)
2. **Analysis Date** (예: 2025-10-11)
3. **Analysts** (market, social, news, fundamentals 중 선택)
4. **Research Depth** (max_debate_rounds: 1-5)
5. **LLM Provider** (OpenAI, Anthropic, Google)
6. **Thinking Agents**
   - Deep Thinker (예: gpt-4o, claude-3-opus)
   - Shallow Thinker (예: gpt-4o-mini, claude-3-haiku)

**프로그래밍 방식 (main.py):**
```python
config = {
    "deep_think_llm": "gpt-4o-mini",
    "quick_think_llm": "gpt-4o-mini",
    "max_debate_rounds": 1,
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    }
}

ta = TradingAgentsGraph(
    selected_analysts=["market", "social", "news", "fundamentals"],
    debug=True,
    config=config
)

_, decision = ta.propagate("NVDA", "2024-05-10")
```

### 출력 (Output)

#### 1. 리포트 파일들 (results/{ticker}/{date}/reports/)

```
reports/
├── market_report.md           # 기술적 분석 리포트
├── sentiment_report.md        # 소셜 감성 리포트
├── news_report.md             # 뉴스 분석 리포트
├── fundamentals_report.md     # 재무 분석 리포트
├── investment_plan.md         # 리서치 팀 결정
├── trader_investment_plan.md  # 트레이더 계획
└── final_trade_decision.md    # 최종 거래 결정
```

#### 2. 실행 로그 (results/{ticker}/{date}/message_tool.log)

```log
10:52:41 [System] Selected ticker: LITM
10:52:41 [System] Analysis date: 2025-10-11
10:52:41 [System] Selected analysts: market, social, news, fundamentals
10:52:43 [Tool Call] get_stock_data(symbol=LITM, start_date=2023-10-01, ...)
10:52:54 [Tool Call] get_indicators(symbol=LITM, indicator=rsi, ...)
...
```

#### 3. 최종 결정 반환값

```python
final_state, decision = ta.propagate("LITM", "2025-10-11")

# decision: "BUY" | "HOLD" | "SELL"
print(decision)  # "HOLD"

# final_state: 모든 중간 상태 포함
{
    "company_of_interest": "LITM",
    "trade_date": "2025-10-11",
    "market_report": "...",
    "sentiment_report": "...",
    "news_report": "...",
    "fundamentals_report": "...",
    "investment_debate_state": {
        "bull_history": "...",
        "bear_history": "...",
        "judge_decision": "..."
    },
    "trader_investment_plan": "...",
    "risk_debate_state": {
        "risky_history": "...",
        "safe_history": "...",
        "neutral_history": "...",
        "judge_decision": "..."
    },
    "final_trade_decision": "HOLD"
}
```

---

## 🚀 향후 개발 참고사항

### 1. 아키텍처 패턴

**Multi-Agent 협업 구조**
```python
# 각 에이전트는 독립적이면서도 AgentState를 통해 정보 공유
class AgentState(TypedDict):
    messages: Annotated[list, operator.add]
    company_of_interest: str
    trade_date: str
    market_report: str
    # ... 각 에이전트의 출력 필드
```

**LangGraph 워크플로우**
```python
workflow = StateGraph(AgentState)

# 노드 추가
workflow.add_node("Market Analyst", market_analyst_node)
workflow.add_node("tools_market", tool_node)

# 조건부 엣지
workflow.add_conditional_edges(
    "Market Analyst",
    should_continue_market,  # tool_calls 있으면 tools로
    ["tools_market", "Msg Clear Market"]
)
```

### 2. 데이터 추상화 패턴

**Vendor Router 패턴**
```python
def route_to_vendor(method: str, *args, **kwargs):
    category = get_category_for_method(method)
    primary_vendor = get_vendor(category, method)
    fallback_vendors = get_fallback_chain(category)
    
    for vendor in [primary_vendor] + fallback_vendors:
        try:
            vendor_impl = VENDOR_METHODS[method][vendor]
            return vendor_impl(*args, **kwargs)
        except RateLimitError:
            continue  # Try next vendor
        except Exception as e:
            log_error(e)
            continue
    
    raise RuntimeError("All vendors failed")
```

### 3. 메모리 및 학습 패턴

```python
class FinancialSituationMemory:
    """과거 결정과 결과를 저장하여 학습"""
    
    def add_memory(self, situation, decision, outcome):
        self.memories.append({
            "situation": situation,
            "decision": decision,
            "outcome": outcome,
            "lesson": self._extract_lesson(decision, outcome)
        })
    
    def retrieve_similar(self, current_situation):
        # 유사한 과거 상황 검색
        return self._search(current_situation)
```

**Reflection 메커니즘**
```python
def reflect_and_remember(self, returns_losses):
    """결과에 따라 각 에이전트 메모리 업데이트"""
    if returns_losses > 0:
        lesson = "Good decision, reinforce this pattern"
    else:
        lesson = "Poor decision, avoid this pattern"
    
    self.bull_memory.add_memory(
        situation=self.curr_state,
        decision="bullish",
        outcome=returns_losses
    )
```

### 4. 유사 앱 개발 시 체크리스트

#### ✅ 기본 구조
- [ ] Multi-Agent 역할 정의 (누가 무엇을 분석하는가?)
- [ ] LangGraph 워크플로우 설계
- [ ] AgentState 스키마 정의
- [ ] 조건부 로직 설계 (언제 다음 단계로?)

#### ✅ 데이터 레이어
- [ ] 필요한 데이터 소스 식별
- [ ] Vendor 추상화 레이어 구현
- [ ] Fallback 메커니즘 설계
- [ ] Rate limit 처리
- [ ] 데이터 캐싱 전략

#### ✅ LLM 통합
- [ ] Tool calling 정의
- [ ] Prompt engineering (각 에이전트별)
- [ ] 비용 최적화 (deep vs quick thinking)
- [ ] 에러 핸들링

#### ✅ UI/UX
- [ ] CLI vs Web UI 선택
- [ ] 실시간 진행 상황 표시
- [ ] 로그 및 디버그 정보
- [ ] 결과 시각화

#### ✅ 성능 및 확장성
- [ ] 병렬 처리 가능한 단계 식별
- [ ] 캐싱 전략
- [ ] 비동기 처리
- [ ] 비용 모니터링

### 5. 코드 템플릿

**새로운 Analyst 추가하기**
```python
# tradingagents/agents/analysts/my_analyst.py

def create_my_analyst(llm):
    def my_analyst_node(state):
        ticker = state["company_of_interest"]
        current_date = state["trade_date"]
        
        tools = [
            my_custom_tool,  # 필요한 도구
        ]
        
        system_message = """
        당신은 [특정 분야] 전문 분석가입니다.
        [구체적 역할과 목표]
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message + "..."),
            MessagesPlaceholder(variable_name="messages"),
        ])
        
        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])
        
        report = result.content if not result.tool_calls else ""
        
        return {
            "messages": [result],
            "my_analyst_report": report,
        }
    
    return my_analyst_node
```

**새로운 Data Source 추가하기**
```python
# tradingagents/dataflows/my_vendor.py

def get_data_from_my_vendor(symbol, start_date, end_date):
    """새로운 벤더에서 데이터 가져오기"""
    try:
        # API 호출
        response = my_vendor_api.get_data(symbol, start_date, end_date)
        return format_data(response)
    except Exception as e:
        raise RuntimeError(f"My vendor error: {e}")

# interface.py에 등록
VENDOR_METHODS = {
    "get_stock_data": {
        "my_vendor": get_data_from_my_vendor,
        # ...
    }
}
```

### 6. 시스템 제약사항 및 특징

**🔒 코드 실행 기능 없음**

TradingAgents는 **Python 코드를 동적으로 생성하거나 실행하지 않습니다**. 

- ❌ PythonREPL, CodeInterpreter 미사용
- ❌ `exec()`, `eval()` 등 동적 코드 실행 없음
- ✅ **사전 정의된 Tool만 사용** (get_stock_data, get_indicators 등)
- ✅ LLM은 Tool 호출만 결정, 코드는 작성하지 않음

**Tool 기반 아키텍처의 장점:**
- 보안: 임의 코드 실행 방지
- 안정성: 검증된 함수만 실행
- 비용 효율: 복잡한 코드 생성 프롬프트 불필요
- 예측 가능성: Tool 출력 형식 일관성

**만약 코드 실행이 필요하다면:**
```python
# LangChain의 PythonREPL Tool 추가 가능
from langchain_experimental.tools import PythonREPLTool

python_repl = PythonREPLTool()

# Agent에 Tool 추가
llm_with_tools = llm.bind_tools([
    get_stock_data,
    get_indicators,
    python_repl,  # 동적 코드 실행 가능
])
```

⚠️ **주의**: 프로덕션 환경에서 동적 코드 실행은 보안 위험이 있으므로 신중히 고려해야 합니다.

### 7. 베스트 프랙티스

**Prompt Engineering**
- 역할을 명확히 정의
- 기대하는 출력 형식 지정 (Markdown, JSON 등)
- Few-shot examples 제공
- 컨텍스트 윈도우 관리

**Error Handling**
- 모든 외부 API 호출에 try-except
- Rate limit 별도 처리
- Fallback 메커니즘
- 의미있는 에러 메시지

**비용 관리**
- Quick thinking LLM은 저렴한 모델 (gpt-4o-mini, claude-haiku)
- Deep thinking LLM은 복잡한 추론에만 사용
- 캐싱 적극 활용
- Token usage 모니터링

**테스트**
- 각 에이전트 독립적으로 테스트
- Mock data로 전체 워크플로우 테스트
- 실제 데이터로 E2E 테스트
- 비용 예산 설정 (테스트 시)

---

## 📌 실행 예시 요약

### CLI 실행
```bash
cd /home/tyk/fin_agents/TradingAgents
python -m cli.main analyze
```

**인터랙티브 선택:**
1. Ticker: LITM
2. Date: 2025-10-11
3. Analysts: market, social, news, fundamentals
4. Research Depth: 1
5. LLM Provider: OpenAI
6. Models: gpt-4o-mini (both)

**실행 시간:** 약 3-4분 (LLM API 호출 포함)

**출력:**
- 7개 Markdown 리포트
- 최종 결정: HOLD
- 실행 로그

### 프로그래밍 실행
```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"

ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("NVDA", "2024-05-10")

print(decision)  # "BUY" / "HOLD" / "SELL"
```

---

## 🎓 학습 포인트

이 시스템을 통해 배울 수 있는 핵심 개념:

1. **Multi-Agent Orchestration**: 여러 AI 에이전트의 협업
2. **LangGraph Workflow**: 복잡한 비즈니스 로직을 그래프로 표현
3. **Data Abstraction**: 여러 데이터 소스를 추상화하여 유연성 확보
4. **LLM Tool Calling**: AI가 외부 도구를 호출하여 작업 수행
5. **Memory & Learning**: 과거 결정으로부터 학습
6. **Fallback Strategies**: 실패 시 대안 경로 자동 전환

---

## 📚 참고 자료

- **LangChain**: https://python.langchain.com/
- **LangGraph**: https://langchain-ai.github.io/langgraph/
- **Alpha Vantage API**: https://www.alphavantage.co/
- **yfinance**: https://pypi.org/project/yfinance/

---

## 📝 변경 이력

- 2025-10-11: 초기 문서 작성 (LITM 실행 예시 기반)

---

**작성자:** GitHub Copilot + Sequential Thinking
**날짜:** 2025-10-11
**버전:** 1.0
