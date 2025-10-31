# TradingAgents 메모리 시스템 설명

**작성일:** 2025-10-30  
**목적:** 메모리 저장 방식과 Phase 2 Tools의 필요성 설명

---

## 💾 메모리 시스템 개요

### 현재 메모리 구조

TradingAgents는 `FinancialSituationMemory` 클래스를 사용하여 과거 경험을 학습합니다:

```python
# tradingagents/agents/utils/memory.py

class FinancialSituationMemory:
    def __init__(self, name, config):
        self.client = OpenAI(base_url=config["backend_url"])
        self.chroma_client = chromadb.Client(Settings(allow_reset=True))
        self.situation_collection = self.chroma_client.create_collection(name=name)
```

### 메모리 저장 위치

#### ⚠️ **현재: IN-MEMORY (휘발성)**

```
chromadb.Client(Settings(allow_reset=True))
```

**특징:**
- 📍 **저장 위치**: RAM (메모리)
- ⏱️ **지속성**: 프로세스가 종료되면 **모두 삭제**
- 💡 **용도**: 단일 세션 내에서만 학습 유지

**문제점:**
```bash
# 세션 1
python3 cli/main.py analyze  # NVDA 분석 → 메모리 저장
# 프로세스 종료

# 세션 2
python3 cli/main.py analyze  # AAPL 분석 → 이전 메모리 사라짐!
```

#### ✅ **개선안: Persistent Storage (영구 저장)**

```python
# 수정 버전
self.chroma_client = chromadb.PersistentClient(
    path="./data/chromadb"  # 디스크에 영구 저장
)
```

**특징:**
- 📍 **저장 위치**: `./data/chromadb/` 디렉토리
- ⏱️ **지속성**: 프로세스 종료 후에도 **유지**
- 💡 **용도**: 장기 학습 축적

---

## 📊 메모리에 저장되는 내용

### 1. Bull Researcher Memory (`bull_memory`)

```python
# 예시
situation = "NVDA in AI boom with strong earnings, PE ratio 50+"
recommendation = "Strong BUY - Momentum continues, raise price target"
```

**저장 시점:** `reflector.reflect_bull_researcher()` 호출 시

### 2. Bear Researcher Memory (`bear_memory`)

```python
situation = "High valuation risk, market euphoria signs"
recommendation = "Caution - Consider taking profits, reduce position"
```

### 3. Trader Memory (`trader_memory`)

```python
situation = "Short: BUY, Swing: BUY, Long: HOLD"
recommendation = "Entered at $450, target $500, stop $430"
```

### 4. Multi-Timeframe Memories (신규)

#### Short-Term Memory (`short_memory`)
```python
situation = "15min chart shows breakout above $455 with volume surge"
recommendation = "Quick entry $455, target $460 (1-2 days)"
```

#### Swing Memory (`swing_memory`)
```python
situation = "Weekly chart bullish flag, 20-day MA support at $430"
recommendation = "Entry zone $430-440, target $500-520 (4-8 weeks)"
```

#### Long-Term Memory (`long_memory`)
```python
situation = "AI/GPU market leadership, P/S ratio reasonable vs growth"
recommendation = "DCA strategy, accumulate on dips, 12-month target $600"
```

---

## 🔄 메모리 작동 원리

### 1. 저장 (Learning)

```python
# tradingagents/graph/reflection.py

def reflect_bull_researcher(self, curr_state, returns_losses, memory):
    # 현재 상황 요약
    situation = f"""
    Symbol: {curr_state['company_of_interest']}
    Analysis: {curr_state['investment_debate_state']['bull_history']}
    Result: {returns_losses}%
    """
    
    # 결과 평가
    if returns_losses > 5:
        recommendation = "Strong positive - Strategy worked well"
    elif returns_losses < -5:
        recommendation = "Negative outcome - Reconsider approach"
    
    # 메모리에 저장
    memory.add_situations([(situation, recommendation)])
```

### 2. 검색 (Recall)

```python
# tradingagents/agents/traders/short_term_trader.py

def short_term_trader_node(state):
    current_situation = f"""
    Symbol: {state['company_of_interest']}
    Price: {current_price}
    Indicators: {technical_indicators}
    """
    
    # 유사한 과거 경험 검색
    memories = memory.get_memories(current_situation, n_matches=3)
    
    # LLM에게 과거 경험 제공
    prompt = f"""
    과거 유사 상황:
    {memories[0]['matched_situation']}
    당시 추천: {memories[0]['recommendation']}
    유사도: {memories[0]['similarity_score']:.2%}
    
    현재 상황에 대한 전략을 수립하세요.
    """
```

### 3. Vector Similarity Search

**ChromaDB + OpenAI Embeddings 사용:**

```
Current Situation
    ↓
OpenAI Embedding API (text-embedding-3-small)
    ↓
Vector [0.123, -0.456, 0.789, ...]
    ↓
ChromaDB Cosine Similarity Search
    ↓
Top 3 Most Similar Past Situations
    ↓
Return to LLM as Context
```

**비용:**
- Embedding API: ~$0.00002 / 1,000 tokens
- 매우 저렴!

---

## 📂 저장 구조 (Persistent 사용 시)

```
TradingAgents_try/
├── data/
│   └── chromadb/              # ChromaDB 저장소
│       ├── bull_memory/       # Bull Researcher 경험
│       ├── bear_memory/       # Bear Researcher 경험
│       ├── trader_memory/     # Original Trader 경험
│       ├── invest_judge_memory/
│       ├── risk_manager_memory/
│       └── short_term_trader_memory/  # 신규
│           ├── swing_trader_memory/
│           └── long_term_trader_memory/
└── eval_results/
    └── {TICKER}/
        └── TradingAgentsStrategy_logs/
            └── full_states_log_{date}.json  # 각 세션 결과
```

---

## 🔧 Phase 2: Tools 추가가 필요한 이유

### 현재 문제점

각 Trader가 **동일한 기본 데이터**만 사용:

```python
# 현재: 모든 Trader가 동일한 tools 사용
tools = [
    get_stock_data,      # 일봉 데이터
    get_indicators,      # 기본 지표 (RSI, MACD 등)
    get_fundamentals,    # 재무제표
    get_news,            # 뉴스
]
```

**문제:**
- Short-Term Trader: 일봉 데이터로는 1-7일 전략 수립이 어려움
- Swing Trader: 패턴 인식이 LLM의 텍스트 분석에만 의존
- Long-Term Trader: 산업/경쟁사 분석이 부족

### Phase 2의 해결책

**타임프레임별 특화 데이터 제공:**

#### 1. Short-Term Tools (고빈도 데이터)

```python
# 신규 tools
get_intraday_data(symbol, interval="15m")
# → "09:30: $450.20, 09:45: $451.50, 10:00: $452.10..."

get_volume_profile(symbol)
# → "High volume zone: $448-$452 (70% of trades)
#     Support: $445, Resistance: $458"

get_support_resistance(symbol, lookback_days=30)
# → "S1: $445, S2: $438, R1: $458, R2: $465"
```

**효과:**
- ✅ 진입/청산 타이밍을 시간 단위로 분석 가능
- ✅ 거래량 기반 핵심 가격대 파악
- ✅ 단기 지지/저항 자동 계산

#### 2. Swing Tools (패턴 분석)

```python
get_chart_patterns(symbol, lookback_days=90)
# → "Detected: Bullish Flag (confidence: 85%)
#     Pattern duration: 3 weeks
#     Breakout target: $500 (+10%)"

get_breakout_analysis(symbol)
# → "Recent breakout: $455 (volume: 2x avg)
#     Next resistance: $480
#     Consolidation range: $450-$460"
```

**효과:**
- ✅ 기술적 패턴 자동 감지
- ✅ 브레이크아웃 레벨 정량화
- ✅ LLM의 부담 감소 (구조화된 데이터)

#### 3. Long-Term Tools (심화 분석)

```python
get_industry_analysis("Semiconductors", "AI Chips")
# → "Industry growth: 25% CAGR (2024-2030)
#     Key trends: AI/ML adoption, automotive electrification
#     Risks: supply chain, geopolitics"

get_competitor_analysis("NVDA")
# → "Market share: NVDA 88%, AMD 10%, Intel 2%
#     NVDA P/E: 45, AMD P/E: 35
#     NVDA margin: 60%, AMD margin: 48%"

get_macro_indicators(["gdp", "interest_rates", "tech_spending"])
# → "GDP growth: 2.5%, Fed rate: 5.25%
#     Tech capex growth: +18% YoY"
```

**효과:**
- ✅ 산업 트렌드 정량화
- ✅ 경쟁사 비교 자동화
- ✅ 매크로 경제 영향 분석

---

## 📊 Phase 2 전후 비교

### Before (현재)

```
Short-Term Trader
  Input: NVDA 일봉 데이터 (30일)
  Output: "기술적으로 강세이나 명확한 진입점 불분명"
  Quality: ⭐⭐⭐ (보통)
```

### After (Phase 2)

```
Short-Term Trader
  Input: 
    - 15분봉 데이터 (1주일)
    - 거래량 프로파일
    - 지지/저항선 자동 계산
  Output: "15:30-15:45 구간에서 $455 진입, $460 목표 (3일)"
  Quality: ⭐⭐⭐⭐⭐ (우수)
```

---

## 🚀 메모리 개선 방안

### 현재 → 영구 저장 변경

```python
# tradingagents/agents/utils/memory.py

class FinancialSituationMemory:
    def __init__(self, name, config):
        # 변경 전
        # self.chroma_client = chromadb.Client(Settings(allow_reset=True))
        
        # 변경 후
        storage_path = config.get("memory_path", "./data/chromadb")
        self.chroma_client = chromadb.PersistentClient(path=storage_path)
        
        # Collection 생성 또는 로드
        try:
            self.situation_collection = self.chroma_client.get_collection(name=name)
            print(f"✅ Loaded existing memory: {name}")
        except:
            self.situation_collection = self.chroma_client.create_collection(name=name)
            print(f"🆕 Created new memory: {name}")
```

### 메모리 통계 확인

```python
def get_memory_stats(self):
    """Get statistics about stored memories"""
    count = self.situation_collection.count()
    return {
        "total_memories": count,
        "collection_name": self.situation_collection.name,
        "storage_type": "persistent" if isinstance(self.chroma_client, chromadb.PersistentClient) else "ephemeral"
    }
```

---

## 💡 추천 작업 순서

### 즉시 개선 (Priority 1)
1. ✅ 메모리를 Persistent로 변경
   - 학습 내용이 누적되도록
   - 장기적인 성능 향상

### 단기 개선 (Priority 2)  
2. ⚠️ Short-Term Tools 추가
   - `get_intraday_data()` (가장 중요!)
   - `get_support_resistance()`

3. ⚠️ Swing Tools 추가
   - `get_chart_patterns()`

### 중기 개선 (Priority 3)
4. 💡 Long-Term Tools 추가
   - `get_industry_analysis()`
   - `get_competitor_analysis()`

---

## 📝 요약

### Phase 2 Tools의 목적
- ✅ **더 전문적인 데이터** 제공
- ✅ **타임프레임별 특화** 분석
- ✅ **LLM의 부담 감소** (구조화된 데이터)
- ✅ **전략 품질 향상** (정량적 근거)

### 메모리 저장 위치
- ⚠️ **현재**: RAM (휘발성, 세션 종료 시 삭제)
- ✅ **개선안**: `./data/chromadb/` (영구 저장)
- 💾 **내용**: 과거 상황 + 추천 + 결과 (Vector 검색)

### 우선순위
1. 메모리 Persistent 전환 (즉시)
2. Intraday Tools 추가 (단기)
3. Pattern/Fundamental Tools (중기)

---

**다음 단계:** 메모리를 영구 저장으로 변경하시겠습니까?
