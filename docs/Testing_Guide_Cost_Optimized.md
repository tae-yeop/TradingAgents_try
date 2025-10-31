# Multi-Timeframe Strategy Testing Guide

## 🎯 목표
비용을 최소화하면서 새로운 Multi-Timeframe 전략 시스템을 테스트합니다.

## 📊 비용 구조 (gpt-4o-mini 기준)

| 테스트 레벨 | API 호출 수 | 예상 비용 | 설명 |
|------------|-----------|----------|------|
| Mock Mode | 0 | **$0.00** | LLM 호출 없음 (권장) |
| 단일 Trader | 1 | ~$0.002 | 한 Trader만 테스트 |
| 3 Traders | 3 | ~$0.006 | Short/Swing/Long 병렬 |
| + Coordinator | 4 | ~$0.008 | 통합 전략 포함 |
| Full System | 10-15 | ~$0.02-0.03 | 전체 그래프 실행 |

## 🚀 테스트 단계별 가이드

### Step 1: Mock Mode로 기본 검증 (무료) ✅

```bash
# 1. 테스트 스크립트 실행
cd /home/tyk/TradingAgents_try
python test_multi_timeframe.py

# 자동으로 실행:
# - Test 1: Mock LLM으로 모든 Trader 테스트
# - Test 2: Prompt 품질 검사
# - Test 3: 실제 API 테스트 (선택 사항)
```

**체크 포인트:**
- [ ] 모든 Trader가 오류 없이 실행되는가?
- [ ] 출력 형식이 예상과 일치하는가?
- [ ] 각 Trader의 출력에 필수 섹션이 포함되는가?
  - Short: Entry/Exit/Stop Loss/Time Horizon
  - Swing: Entry Zone/Targets/Pattern Analysis
  - Long: Investment Thesis/DCA Plan/Fair Value
  - Coordinator: Multi-timeframe Table/Investor Matching

### Step 2: 개별 Trader 실제 API 테스트 (저비용)

```python
# test_single_trader.py
from tradingagents.test_config import get_test_llm, TEST_CONFIG
from tradingagents.agents.traders import create_short_term_trader
from tradingagents.agents.utils.memory import FinancialSituationMemory

# 단 하나의 Trader만 테스트 (비용: ~$0.002)
llm = get_test_llm("short_term_trader", use_mock=False)
memory = FinancialSituationMemory("test_short", TEST_CONFIG)
trader = create_short_term_trader(llm, memory)

test_state = {
    "company_of_interest": "NVDA",
    "trade_date": "2025-10-30",
    "market_report": "Strong uptrend, RSI 65, MACD positive",
    "sentiment_report": "Very positive",
    "news_report": "Earnings beat expectations",
}

result = trader(test_state)
print(result["short_strategy"])
```

**체크 포인트:**
- [ ] 출력이 합리적인가?
- [ ] 입력 데이터를 적절히 반영하는가?
- [ ] 구체적인 숫자 (가격, %)가 포함되는가?

### Step 3: 3 Traders + Coordinator 통합 테스트

```bash
# test_multi_timeframe.py에서 real API 테스트 선택
python test_multi_timeframe.py
# 프롬프트에서 "yes" 입력

# 비용: ~$0.008
```

**체크 포인트:**
- [ ] 3개 전략이 모두 생성되는가?
- [ ] Coordinator가 전략 간 차이를 설명하는가?
- [ ] 투자자 프로필별 추천이 명확한가?

### Step 4: 전체 시스템 통합 (현재 미완성 - 다음 단계)

전체 시스템 통합을 위해서는 `tradingagents/graph/setup.py`에 새 Trader들을 추가해야 합니다.

```python
# TODO: setup.py 수정 필요
# Research Manager 이후에 3개 Trader를 병렬로 실행
# 그 후 Strategy Coordinator로 통합
```

## 💡 비용 최소화 전략

### 1. Mock Mode 최대 활용
```python
# tradingagents/test_config.py
TEST_CONFIG["use_mock_llm"] = True  # 모든 개발 단계에서 사용
```

### 2. 캐싱 활성화 (예정)
```python
TEST_CONFIG["cache_llm_responses"] = True
# 동일한 입력에 대해 이전 응답 재사용
```

### 3. 저렴한 모델 사용
```python
TEST_CONFIG["quick_think_llm"] = "gpt-4o-mini"  # 가장 저렴
TEST_CONFIG["deep_think_llm"] = "gpt-4o-mini"   # 장기 전략에도 mini 사용 (테스트 시)
```

### 4. 단계별 테스트
- ❌ 처음부터 전체 시스템 실행
- ✅ 개별 컴포넌트 → 통합 → 전체 순으로 진행

### 5. Debate Rounds 최소화
```python
TEST_CONFIG["max_debate_rounds"] = 1  # 최소값
TEST_CONFIG["max_risk_discuss_rounds"] = 1
```

## 📈 다음 단계 (비용 발생 순서)

### Phase 1: 현재 완료 ✅ (무료)
- [x] 3개 Trader 구현
- [x] Strategy Coordinator 구현
- [x] Mock 테스트 환경 구축
- [x] 비용 최적화 도구 제공

### Phase 2: 실제 API 검증 (저비용: ~$0.02)
- [ ] 개별 Trader 실제 출력 품질 확인
- [ ] 여러 종목으로 테스트 (NVDA, AAPL, TSLA 등)
- [ ] 다양한 시장 상황 테스트 (상승/하락/횡보)

### Phase 3: 그래프 통합 (중비용: ~$0.10)
- [ ] `setup.py` 수정: 3 Traders를 그래프에 추가
- [ ] Propagation 로직 업데이트
- [ ] E2E 테스트 (Analysts → Traders → Risk)

### Phase 4: 프로덕션 준비 (고비용: ~$0.50-1.00)
- [ ] 여러 종목 일괄 테스트
- [ ] 메모리 학습 기능 테스트
- [ ] CLI 통합 및 UI 개선
- [ ] 백테스팅 (과거 데이터로 검증)

## 🎓 비용 추적

테스트할 때마다 기록:

| 날짜 | 테스트 | API 호출 | 예상 비용 | 실제 비용 |
|-----|--------|---------|----------|----------|
| 2025-10-30 | Mock 테스트 | 0 | $0.00 | $0.00 |
| | | | | |

OpenAI Dashboard에서 실제 비용 확인:
https://platform.openai.com/usage

## ⚠️ 주의사항

1. **항상 Mock으로 먼저 테스트**: 로직 오류는 무료로 발견
2. **작은 단위부터**: 전체 시스템보다 개별 컴포넌트
3. **예상 비용 확인**: `print_cost_estimate()` 함수 활용
4. **캐시 활용**: 같은 종목/날짜는 결과 재사용
5. **비용 알림 설정**: OpenAI 대시보드에서 $5, $10 알림 설정

## 🆘 문제 해결

### "Import could not be resolved" 에러
```bash
# 가상환경 활성화 확인
source .venv/bin/activate  # 또는 conda activate tradingagents

# 패키지 재설치
pip install -e .
```

### Mock이 작동하지 않음
```python
# test_config.py 확인
TEST_CONFIG["use_mock_llm"] = True  # 반드시 True

# 또는 함수 호출 시 명시적으로
llm = get_test_llm("short_term_trader", use_mock=True)
```

### API 키 에러
```bash
# .env 파일 확인
cat .env | grep OPENAI_API_KEY

# 환경 변수 설정
export OPENAI_API_KEY=your_key_here
```

## 📞 도움 요청

문제가 있으면:
1. Mock 모드로 먼저 테스트
2. 에러 메시지 전체 복사
3. 어떤 단계에서 발생했는지 명시
4. 비용 걱정 없이 질문하세요!
