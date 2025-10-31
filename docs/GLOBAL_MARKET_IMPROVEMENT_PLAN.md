# 🌍 글로벌 시장 지원 개선 계획
## Global Market Support Improvement Plan

**작성일**: 2025-10-30  
**현재 상태**: Phase 2 완료 (미국 주식 중심)  
**목표**: 한국, 일본, 중국, 유럽 등 글로벌 주식 완전 지원

---

## 📊 현재 문제점 분석 (042660.KS 케이스 스터디)

### ❌ 발견된 문제들:

1. **뉴스 데이터 부재**
   - 에러 메시지: "error retrieving news data for the company with ticker 042660.KS"
   - 원인: Alpha Vantage API가 한국 주식 뉴스를 제공하지 않음
   - 영향: News Analyst가 글로벌 매크로 뉴스만 제공, 기업 특화 뉴스 없음

2. **펀더멘털 데이터 부재**
   - 에러 메시지: "no data was returned or is currently available"
   - 원인: yfinance가 한국 주식의 재무제표 데이터 제공 제한
   - 영향: Fundamentals Analyst가 기본 분석을 전혀 수행하지 못함

3. **개별 Trader 전략 누락**
   - unified_strategy.md만 생성, short/swing/long_strategy.md 미생성
   - 원인: 이전에 수정한 sender name 버그 (이미 수정됨)

4. **언어/문화적 맥락 부족**
   - 한국 시장 특성 (코스피/코스닥 구분, 외국인 투자 비중 등) 반영 안됨
   - 거래 시간대 차이 고려 부족

5. **소셜 미디어 데이터 제한**
   - Reddit 중심의 데이터 수집 → 한국 주식은 Reddit 논의 거의 없음
   - 한국의 경우 네이버 증권, 다음 카페, 디시인사이드 등이 주요 소스

---

## 🎯 개선 목표

### Phase 3: 글로벌 시장 완전 지원 (Global Market Full Support)

**핵심 원칙**:
1. **데이터 소스 다각화**: 단일 API 의존 탈피
2. **지역별 커스터마이징**: 시장별 특성 반영
3. **Fallback 메커니즘**: 데이터 실패 시 대체 전략
4. **언어 지원**: 한국어, 일본어, 중국어 뉴스 처리

---

## 📋 Phase 3 구현 계획

### **Task 1: 다중 데이터 소스 통합 (Multi-Source Integration)**

#### 1.1 뉴스 데이터 소스 확장

**목표**: Alpha Vantage 실패 시 Google News, Bing News, RSS로 대체

**구현**:
```python
# tradingagents/dataflows/news_aggregator.py (신규 생성)

class GlobalNewsAggregator:
    """
    Multi-source news aggregator with fallback mechanism
    """
    
    def get_news(self, ticker: str, company_name: str, start_date: str, end_date: str):
        """
        Try multiple news sources in priority order:
        1. Alpha Vantage (for US stocks)
        2. Google News (for all markets)
        3. Bing News API
        4. RSS Feeds (market-specific)
        """
        
        # Detect market from ticker suffix
        market = self._detect_market(ticker)
        
        # Source 1: Alpha Vantage
        if market == "US":
            news = self._try_alpha_vantage(ticker, start_date, end_date)
            if news: return news
        
        # Source 2: Google News (primary fallback)
        news = self._try_google_news(company_name, market, start_date, end_date)
        if news: return news
        
        # Source 3: Bing News API
        news = self._try_bing_news(company_name, market)
        if news: return news
        
        # Source 4: Market-specific RSS
        news = self._try_rss_feeds(ticker, market)
        if news: return news
        
        return self._generate_no_news_fallback(ticker, market)
    
    def _detect_market(self, ticker: str) -> str:
        """Detect market from ticker suffix"""
        if ticker.endswith('.KS') or ticker.endswith('.KQ'):
            return "KOREA"
        elif ticker.endswith('.T'):
            return "JAPAN"
        elif ticker.endswith('.SS') or ticker.endswith('.SZ'):
            return "CHINA"
        elif ticker.endswith('.L'):
            return "UK"
        else:
            return "US"
    
    def _try_google_news(self, company_name: str, market: str, start_date: str, end_date: str):
        """
        Use existing googlenews_utils but enhance with market-specific queries
        """
        queries = self._build_market_queries(company_name, market)
        # Existing getNewsData from googlenews_utils.py
        # But add language support for KR/JP/CN
        pass
```

**한국 시장 특화 뉴스 소스**:
- Naver Finance API: `https://finance.naver.com/item/news.naver?code=042660`
- KRX 공시: `https://kind.krx.co.kr/`
- 네이버 뉴스 RSS
- 연합뉴스 API

**일본 시장**:
- Yahoo! Finance Japan
- Nikkei API
- Bloomberg Japan

**중국 시장**:
- Sina Finance
- East Money
- Tencent Finance

---

#### 1.2 펀더멘털 데이터 소스 확장

**문제**: yfinance가 한국 주식 재무제표를 제공하지 않음

**해결책**:

```python
# tradingagents/dataflows/fundamental_aggregator.py (신규 생성)

class GlobalFundamentalAggregator:
    """
    Multi-source fundamental data with market-specific providers
    """
    
    def get_fundamentals(self, ticker: str, market: str):
        """
        Priority order by market:
        - US: yfinance → Alpha Vantage → Financial Modeling Prep
        - Korea: FinanceDataReader → KRX OpenAPI → yfinance
        - Japan: yfinance → J-Quants
        - China: yfinance → Tushare
        """
        
        if market == "KOREA":
            return self._get_korea_fundamentals(ticker)
        elif market == "JAPAN":
            return self._get_japan_fundamentals(ticker)
        elif market == "CHINA":
            return self._get_china_fundamentals(ticker)
        else:
            return self._get_us_fundamentals(ticker)
    
    def _get_korea_fundamentals(self, ticker: str):
        """
        한국 주식 재무데이터 수집
        """
        # Source 1: FinanceDataReader (무료, 한국 특화)
        try:
            import FinanceDataReader as fdr
            # 재무제표
            df_fs = fdr.DataReader(ticker, 'financial-statement')
            # 가격 데이터
            df_price = fdr.DataReader(ticker)
            return self._format_korea_data(df_fs, df_price)
        except:
            pass
        
        # Source 2: KRX OpenAPI (공식 데이터)
        try:
            data = self._fetch_krx_api(ticker)
            return data
        except:
            pass
        
        # Source 3: yfinance (제한적이지만 시도)
        try:
            import yfinance as yf
            ticker_obj = yf.Ticker(ticker)
            info = ticker_obj.info
            return self._format_yf_korea(info)
        except:
            pass
        
        return self._generate_no_fundamental_fallback(ticker, "KOREA")
```

**필요한 라이브러리**:
- `FinanceDataReader`: 한국 주식 데이터 전문 (무료)
- `pykrx`: 한국거래소 공식 API (무료)
- `yfinance`: 기존 사용 중
- `tushare`: 중국 시장 (무료/유료)
- `jpx-api`: 일본거래소 API

---

### **Task 2: 지역별 Analyst 커스터마이징**

#### 2.1 Market-Aware Analyst System Prompts

**목표**: Analyst들이 시장별 특성을 이해하고 분석

**구현**:
```python
# tradingagents/agents/analysts/market_analyst.py

def get_market_specific_context(market: str) -> str:
    """
    Return market-specific analysis guidelines
    """
    contexts = {
        "KOREA": """
        한국 시장 특성:
        - 코스피(KOSPI) vs 코스닥(KOSDAQ) 구분
        - 외국인 투자자 비중이 중요 (순매수/순매도)
        - 기관 투자자 동향 주목
        - 삼성전자 영향력 (코스피 시가총액 20%+)
        - 거래 시간: 09:00-15:30 KST
        - 가격제한폭: ±30% (코스피), ±30% (코스닥)
        - 주요 지표: 외국인/기관 순매수, 신용잔고율
        """,
        
        "JAPAN": """
        일본 시장 특성:
        - 도쿄증권거래소(TSE) Prime/Standard/Growth 구분
        - 엔화 환율 영향 크게 받음
        - 거래 시간: 09:00-11:30, 12:30-15:00 JST
        - 가격제한폭: 제한 없음 (서킷브레이커만)
        - Nikkei 225, TOPIX 영향
        - 주요 지표: 신용배율, 공매도 비중
        """,
        
        "CHINA": """
        중국 시장 특성:
        - 상하이(SSE) vs 심천(SZSE) 거래소
        - A주(내국인) vs H주(홍콩) 구분
        - 정부 정책 영향 매우 큼
        - 거래 시간: 09:30-11:30, 13:00-15:00 CST
        - 가격제한폭: ±10%
        - 주요 지표: 북향자금(북상자금), 정부 정책 발표
        """
    }
    return contexts.get(market, "")
```

---

#### 2.2 Enhanced Tool Functions with Market Support

**Phase 2에서 만든 9개 도구 개선**:

```python
# tradingagents/agents/utils/fundamental_tools.py (기존 파일 수정)

@tool
def get_fundamental_metrics(symbol: str) -> str:
    """
    Get fundamental metrics with market-specific data sources
    """
    # Detect market
    market = detect_market(symbol)
    
    # Market-specific data fetching
    if market == "KOREA":
        data = get_korea_fundamentals(symbol)
        # 한국 특화 지표 추가
        # - 외국인 지분율
        # - PBR (한국에서 중요)
        # - 배당수익률
        # - 자기자본비율
    elif market == "JAPAN":
        data = get_japan_fundamentals(symbol)
    elif market == "CHINA":
        data = get_china_fundamentals(symbol)
    else:
        data = get_us_fundamentals(symbol)  # 기존 로직
    
    return format_fundamental_report(data, market)
```

---

### **Task 3: 소셜 미디어 데이터 지역화**

#### 3.1 Market-Specific Social Media Sources

**문제**: Reddit은 한국/일본/중국 주식 논의가 거의 없음

**해결책**:

```python
# tradingagents/dataflows/social_aggregator.py (신규 생성)

class GlobalSocialAggregator:
    """
    Market-specific social media data aggregation
    """
    
    def get_social_sentiment(self, ticker: str, company_name: str, market: str):
        """
        Aggregate social sentiment from market-specific sources
        """
        if market == "KOREA":
            return self._get_korea_social(ticker, company_name)
        elif market == "JAPAN":
            return self._get_japan_social(ticker, company_name)
        elif market == "CHINA":
            return self._get_china_social(ticker, company_name)
        else:
            return self._get_us_social(ticker)  # 기존 Reddit
    
    def _get_korea_social(self, ticker: str, company_name: str):
        """
        한국 소셜 미디어 감성 분석
        """
        sources = []
        
        # 1. 네이버 증권 토론실
        naver_data = self._scrape_naver_stock_forum(ticker)
        sources.append(naver_data)
        
        # 2. 다음 주식 카페
        daum_data = self._scrape_daum_cafe(company_name)
        sources.append(daum_data)
        
        # 3. Twitter/X 한국어 트윗
        twitter_data = self._search_twitter_kr(company_name)
        sources.append(twitter_data)
        
        # 4. 38커뮤니케이션 (주식 커뮤니티)
        community_data = self._scrape_38comm(ticker)
        sources.append(community_data)
        
        return self._aggregate_sentiment(sources, language="ko")
```

**한국 주요 소스**:
- 네이버 증권 토론실
- 다음 주식 카페
- 38커뮤니케이션
- 아이투자
- 팍스넷

**일본 주요 소스**:
- Yahoo! Finance Japan 게시판
- 2ch (2channel) 주식 게시판
- Twitter Japan

**중국 주요 소스**:
- Weibo (微博)
- Xueqiu (雪球)
- East Money forums

---

### **Task 4: 언어 지원 및 번역**

#### 4.1 Multi-Language News Processing

**문제**: 한국어/일본어/중국어 뉴스를 영어 LLM이 처리 못함

**해결책**:

```python
# tradingagents/utils/translator.py (신규 생성)

class NewsTranslator:
    """
    Translate non-English news to English for LLM processing
    """
    
    def __init__(self):
        # Use Google Translate API (free tier) or DeepL
        from googletrans import Translator
        self.translator = Translator()
    
    def translate_news(self, news_data: dict, source_lang: str) -> dict:
        """
        Translate news title and snippet to English
        """
        if source_lang == "en":
            return news_data
        
        translated = {}
        for article in news_data['articles']:
            article['title_en'] = self.translator.translate(
                article['title'], 
                src=source_lang, 
                dest='en'
            ).text
            article['snippet_en'] = self.translator.translate(
                article['snippet'], 
                src=source_lang, 
                dest='en'
            ).text
            article['original_language'] = source_lang
        
        return translated
```

**필요 라이브러리**:
- `googletrans`: 무료 Google Translate
- `deepl`: DeepL API (더 정확, 유료)
- `langdetect`: 언어 자동 감지

---

### **Task 5: Market Context & Trading Hours**

#### 5.1 Market-Aware Trading Recommendations

```python
# tradingagents/utils/market_context.py (신규 생성)

class MarketContext:
    """
    Provide market-specific context for trading decisions
    """
    
    MARKET_INFO = {
        "KOREA": {
            "exchange": "KRX (Korea Exchange)",
            "segments": ["KOSPI", "KOSDAQ"],
            "trading_hours": "09:00-15:30 KST",
            "price_limit": "±30%",
            "settlement": "T+2",
            "currency": "KRW",
            "key_indices": ["KOSPI", "KOSDAQ"],
            "key_factors": [
                "외국인 순매수/순매도",
                "기관 투자자 동향",
                "환율 (USD/KRW)",
                "중국 경제 영향",
                "반도체/전자 섹터 영향"
            ]
        },
        "JAPAN": {
            "exchange": "TSE (Tokyo Stock Exchange)",
            "segments": ["Prime", "Standard", "Growth"],
            "trading_hours": "09:00-11:30, 12:30-15:00 JST",
            "price_limit": "None (circuit breaker only)",
            "settlement": "T+2",
            "currency": "JPY",
            "key_indices": ["Nikkei 225", "TOPIX"],
            "key_factors": [
                "엔화 환율",
                "미국 금리",
                "BOJ 정책",
                "수출 데이터"
            ]
        },
        "CHINA": {
            "exchange": "SSE/SZSE",
            "segments": ["A-shares", "B-shares"],
            "trading_hours": "09:30-11:30, 13:00-15:00 CST",
            "price_limit": "±10%",
            "settlement": "T+1",
            "currency": "CNY",
            "key_indices": ["SSE Composite", "CSI 300"],
            "key_factors": [
                "정부 정책",
                "북향자금 (홍콩 → 본토)",
                "부동산 시장",
                "PMI 지표"
            ]
        }
    }
    
    def get_market_context(self, ticker: str) -> dict:
        """Get comprehensive market context"""
        market = detect_market(ticker)
        return self.MARKET_INFO.get(market, {})
```

---

## 🚀 구현 우선순위 (Implementation Priority)

### **High Priority (즉시 필요)**

1. ✅ **뉴스 데이터 Fallback** (Task 1.1)
   - Google News 통합 (기존 googlenews_utils.py 활용)
   - 시장별 쿼리 최적화
   - 난이도: ⭐⭐ (Medium)
   - 예상 시간: 4-6시간

2. ✅ **펀더멘털 데이터 다각화** (Task 1.2)
   - FinanceDataReader 통합 (한국)
   - pykrx 통합 (한국)
   - 난이도: ⭐⭐⭐ (High)
   - 예상 시간: 8-12시간

3. ✅ **Market Detection & Context** (Task 5)
   - 티커로부터 시장 자동 감지
   - 시장별 메타데이터 제공
   - 난이도: ⭐ (Low)
   - 예상 시간: 2-3시간

### **Medium Priority (단계적 개선)**

4. ⚠️ **번역 시스템** (Task 4)
   - 한국어 뉴스 → 영어 번역
   - 일본어/중국어 지원
   - 난이도: ⭐⭐ (Medium)
   - 예상 시간: 4-6시간

5. ⚠️ **Analyst Prompt 개선** (Task 2)
   - 시장별 System Prompt
   - 시장 특성 반영
   - 난이도: ⭐⭐ (Medium)
   - 예상 시간: 6-8시간

### **Low Priority (선택적)**

6. 🔵 **소셜 미디어 지역화** (Task 3)
   - 네이버 증권 크롤링
   - 다음 카페 크롤링
   - 난이도: ⭐⭐⭐⭐ (Very High - 법적 이슈, 크롤링 방지)
   - 예상 시간: 12-20시간

---

## 📦 필요 라이브러리 설치

```bash
# 기존 requirements.txt에 추가
cat >> requirements.txt << EOF

# Global Market Support
FinanceDataReader>=0.9.50  # 한국 주식 데이터
pykrx>=1.0.40              # 한국거래소 공식 API
googletrans==4.0.0rc1      # 번역 (무료)
langdetect>=1.0.9          # 언어 감지

# Optional (더 나은 번역)
# deepl>=1.15.0            # DeepL API (유료지만 정확)

# Optional (중국/일본 시장)
# tushare>=1.2.89          # 중국 주식 데이터
# jpx-api>=0.1.0           # 일본 주식 데이터
EOF
```

---

## 🧪 테스트 계획

### Test Suite 1: 한국 주식
```python
# test_korean_stocks.py
TEST_TICKERS = [
    "005930.KS",  # 삼성전자 (대형주)
    "035720.KS",  # 카카오 (IT)
    "068270.KQ",  # 셀트리온 (코스닥 바이오)
]

def test_korean_news():
    """뉴스 데이터 수집 테스트"""
    aggregator = GlobalNewsAggregator()
    news = aggregator.get_news("005930.KS", "삼성전자", ...)
    assert len(news) > 0
    assert "title_en" in news[0]  # 번역 확인

def test_korean_fundamentals():
    """재무 데이터 수집 테스트"""
    aggregator = GlobalFundamentalAggregator()
    data = aggregator.get_fundamentals("005930.KS", "KOREA")
    assert "P/E" in data or "PER" in data
    assert "ROE" in data
```

### Test Suite 2: 일본 주식
```python
TEST_TICKERS = [
    "7203.T",   # 토요타
    "9984.T",   # 소프트뱅크
]
```

### Test Suite 3: 중국 주식
```python
TEST_TICKERS = [
    "9988.HK",   # 알리바바 (홍콩)
    "0700.HK",   # 텐센트 (홍콩)
]
```

---

## 📊 성공 지표 (Success Metrics)

### Phase 3 완료 기준:

1. ✅ **데이터 커버리지**
   - [ ] 한국 주식 뉴스 수집률 > 80%
   - [ ] 한국 주식 재무제표 수집률 > 90%
   - [ ] 일본 주식 데이터 수집률 > 70%
   - [ ] 중국 주식 데이터 수집률 > 60%

2. ✅ **분석 품질**
   - [ ] Fundamentals Analyst 보고서 생성률 100%
   - [ ] News Analyst 보고서 생성률 100%
   - [ ] 시장별 특성 반영 확인

3. ✅ **실행 안정성**
   - [ ] 데이터 실패 시 Fallback 작동
   - [ ] 에러율 < 5%
   - [ ] 평균 실행 시간 < 5분

---

## 🎯 Quick Win: 최소 개선안 (MVP)

**즉시 적용 가능한 최소 개선**으로 한국 주식 지원:

### Step 1: FinanceDataReader 통합 (2시간)
```python
# tradingagents/dataflows/korea_finance.py
import FinanceDataReader as fdr

def get_korea_fundamentals(ticker: str):
    """한국 주식 재무 데이터"""
    try:
        # 재무제표
        fs = fdr.DataReader(ticker, 'financial-statement')
        # 기업정보
        info = fdr.StockListing('KRX')
        stock_info = info[info['Code'] == ticker.replace('.KS', '').replace('.KQ', '')]
        
        return format_data(fs, stock_info)
    except:
        return "No data available"
```

### Step 2: Google News 한국어 검색 (1시간)
```python
# 기존 googlenews_utils.py 수정
def getNewsData(query, start_date, end_date, language="en"):
    # 한국 주식이면 한국어로 검색
    if ".KS" in query or ".KQ" in query:
        query = f"{query} 주식 OR 실적 OR 전망"  # 한국어 키워드 추가
        # 네이버 뉴스 우선 검색
        url = f"https://search.naver.com/search.naver?where=news&query={query}"
```

### Step 3: Market Context 추가 (1시간)
```python
# Analyst system prompt에 추가
if market == "KOREA":
    context = "이 종목은 한국 시장입니다. 외국인/기관 순매수 동향을 주목하세요."
```

**총 구현 시간: 4시간**  
**효과**: 한국 주식 분석 품질 50% 이상 개선

---

## 🔄 마이그레이션 계획

### Phase 2 → Phase 3 전환:

1. **기존 도구 유지** (Backward Compatible)
   - 미국 주식은 기존 Phase 2 도구 그대로 사용
   - 새로운 Aggregator가 시장별로 분기

2. **점진적 통합**
   - Week 1: MVP (Quick Win) 구현
   - Week 2: High Priority 완료
   - Week 3: Medium Priority 완료
   - Week 4: 테스트 및 최적화

3. **설정 파일 확장**
```python
# tradingagents/default_config.py
DEFAULT_CONFIG = {
    "data_vendors": {
        "us_news": "alpha_vantage",
        "us_fundamentals": "yfinance",
        "kr_news": "google_news",
        "kr_fundamentals": "FinanceDataReader",
        "jp_news": "google_news",
        "jp_fundamentals": "yfinance",
    }
}
```

---

## 💡 추가 개선 아이디어

### 1. **환율 자동 변환**
- 한국 원화(KRW) → USD 변환
- 보고서에 USD 기준 가격 병기

### 2. **시장 시간대 고려**
- 한국 시장 마감 후 분석 시 "장 마감" 표시
- 미국 시장 개장 중이면 실시간 데이터 강조

### 3. **ETF 지원**
- KODEX, TIGER 등 한국 ETF
- 일본 ETF (1306.T 등)

### 4. **공매도 데이터**
- 한국은 공매도 비중이 중요
- KRX API에서 수집 가능

---

## 📝 결론

### 현재 상태:
- ✅ Phase 2 완료: 미국 주식 완벽 지원
- ⚠️ 글로벌 주식: 기술적 데이터만 가능, 뉴스/펀더멘털 부족

### Phase 3 완료 후:
- ✅ 한국 주식: 완전 지원 (뉴스, 재무, 소셜)
- ✅ 일본/중국 주식: 기본 지원
- ✅ Fallback 메커니즘: 데이터 실패 시에도 분석 가능
- ✅ 다언어 지원: 한/일/중 뉴스 처리

### ROI (투자 대비 효과):
- **Quick Win (4시간)**: 한국 주식 지원 50% 개선
- **Full Phase 3 (40시간)**: 글로벌 시장 90% 커버리지

---

**다음 단계**: Quick Win MVP부터 시작할까요, 아니면 Full Phase 3 구현을 진행할까요?
