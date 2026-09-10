"""
FRED (Federal Reserve Economic Data) API
- FRED_API_KEY 환경변수 필요
- 미국 경제지표 수집: HY OAS, 10Y Treasury, Fed Funds Rate 등
"""

from typing import Optional, List
from langchain_core.tools import tool
import json
import os
from datetime import datetime, timedelta


@tool
def get_fred_indicator(series_id: str, days: int = 30) -> str:
    """
    FRED API로 경제지표 조회.
    
    Args:
        series_id: FRED 시리즈 ID (예: "BAMLH0A0HYM2", "DGS10")
        days: 조회 기간 (일)
    
    Returns:
        JSON 형식 데이터
    """
    import requests
    
    api_key = os.getenv("FRED_API_KEY")
    
    if not api_key:
        return json.dumps({
            "series_id": series_id,
            "error": "FRED_API_KEY 없음"
        }, ensure_ascii=False, indent=2)
    
    try:
        # 날짜 범위
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # FRED API
        url = "https://api.stlouisfed.org/fred/series/observations"
        params = {
            "series_id": series_id,
            "api_key": api_key,
            "file_type": "json",
            "observation_start": start_date.strftime("%Y-%m-%d"),
            "observation_end": end_date.strftime("%Y-%m-%d"),
            "sort_order": "desc"
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code != 200:
            return json.dumps({
                "series_id": series_id,
                "error": f"API 호출 실패 (Status: {response.status_code})"
            }, ensure_ascii=False, indent=2)
        
        data = response.json()
        
        # 최신 값 추출
        observations = data.get("observations", [])
        
        if len(observations) == 0:
            return json.dumps({
                "series_id": series_id,
                "error": "데이터 없음"
            }, ensure_ascii=False, indent=2)
        
        # 최신 유효 값 찾기 (. 제외)
        latest_value = None
        latest_date = None
        
        for obs in observations:
            if obs.get("value") != ".":
                latest_value = float(obs.get("value"))
                latest_date = obs.get("date")
                break
        
        if latest_value is None:
            return json.dumps({
                "series_id": series_id,
                "error": "유효한 데이터 없음"
            }, ensure_ascii=False, indent=2)
        
        # 과거 값 (변화 계산용)
        prev_value = None
        for obs in observations[1:]:
            if obs.get("value") != ".":
                prev_value = float(obs.get("value"))
                break
        
        change = None
        if prev_value:
            change = round(latest_value - prev_value, 2)
        
        result = {
            "series_id": series_id,
            "latest_value": latest_value,
            "latest_date": latest_date,
            "previous_value": prev_value,
            "change": change,
            "unit": data.get("units", ""),
            "title": data.get("title", series_id)
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except Exception as e:
        return json.dumps({
            "series_id": series_id,
            "error": f"get_fred_indicator 실패: {str(e)}"
        }, ensure_ascii=False, indent=2)


@tool
def get_fred_macro_indicators() -> str:
    """
    주요 FRED 경제지표 일괄 조회.
    
    지표:
    - BAMLH0A0HYM2: High Yield OAS (신용 스프레드)
    - DGS10: 10-Year Treasury Rate
    - DFF: Federal Funds Effective Rate
    - DEXKOUS: USD/KRW 환율
    - VIXCLS: VIX 지수
    
    Returns:
        JSON 형식 통합 데이터
    """
    indicators = {
        "hy_oas": "BAMLH0A0HYM2",       # High Yield OAS (bp)
        "treasury_10y": "DGS10",         # 10년물 국채 수익률 (%)
        "fed_funds": "DFF",              # 연준 기준금리 (%)
        "usd_krw": "DEXKOUS",            # USD/KRW 환율
        "vix": "VIXCLS"                  # VIX 지수
    }
    
    results = {}
    
    for key, series_id in indicators.items():
        try:
            result_str = get_fred_indicator.invoke({"series_id": series_id, "days": 30})
            result = json.loads(result_str)
            
            if "error" not in result:
                results[key] = {
                    "value": result.get("latest_value"),
                    "date": result.get("latest_date"),
                    "change": result.get("change"),
                    "title": result.get("title")
                }
            else:
                results[key] = {"error": result.get("error")}
        except Exception as e:
            results[key] = {"error": str(e)}
    
    return json.dumps(results, ensure_ascii=False, indent=2)
