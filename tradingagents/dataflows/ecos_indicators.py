"""
ECOS (한국은행 경제통계) API
- ECOS_API_KEY 환경변수 필요
- 한국 경제지표: 기준금리, CPI, 실업률, 산업생산, M2 등
"""

from typing import Optional
from langchain_core.tools import tool
import json
import os
from datetime import datetime, timedelta


@tool
def get_ecos_indicator(
    stat_code: str, 
    item_code: str = "0", 
    months: int = 3
) -> str:
    """
    ECOS API로 한국 경제지표 조회.
    
    Args:
        stat_code: 통계표 코드
        item_code: 항목 코드 (기본: "0")
        months: 조회 기간 (개월)
    
    주요 통계코드:
    - 722Y001: 한국은행 기준금리
    - 901Y009: 소비자물가지수 (CPI)
    - 200Y003: 실업률
    - 400Y014: 산업생산지수
    - 101Y002: 통화량 (M2)
    
    Returns:
        JSON 형식 데이터
    """
    import requests
    
    api_key = os.getenv("ECOS_API_KEY")
    
    if not api_key:
        return json.dumps({
            "stat_code": stat_code,
            "error": "ECOS_API_KEY 없음"
        }, ensure_ascii=False, indent=2)
    
    try:
        # 날짜 범위 (YYYYMM 형식)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        start_period = start_date.strftime("%Y%m")
        end_period = end_date.strftime("%Y%m")
        
        # ECOS API
        url = f"https://ecos.bok.or.kr/api/StatisticSearch/{api_key}/json/kr/1/100/{stat_code}/M/{start_period}/{end_period}/{item_code}"
        
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return json.dumps({
                "stat_code": stat_code,
                "error": f"API 호출 실패 (Status: {response.status_code})"
            }, ensure_ascii=False, indent=2)
        
        data = response.json()
        
        # 에러 체크
        if "StatisticSearch" not in data:
            return json.dumps({
                "stat_code": stat_code,
                "error": "데이터 없음 (통계코드 확인 필요)"
            }, ensure_ascii=False, indent=2)
        
        rows = data["StatisticSearch"].get("row", [])
        
        if len(rows) == 0:
            return json.dumps({
                "stat_code": stat_code,
                "error": "데이터 없음"
            }, ensure_ascii=False, indent=2)
        
        # 최신 데이터
        latest = rows[-1]
        prev = rows[-2] if len(rows) > 1 else None
        
        latest_value = float(latest.get("DATA_VALUE", 0))
        latest_date = latest.get("TIME", "")
        
        prev_value = None
        change = None
        
        if prev:
            prev_value = float(prev.get("DATA_VALUE", 0))
            change = round(latest_value - prev_value, 2)
        
        result = {
            "stat_code": stat_code,
            "stat_name": latest.get("STAT_NAME", ""),
            "item_name": latest.get("ITEM_NAME1", ""),
            "latest_value": latest_value,
            "latest_date": latest_date,
            "previous_value": prev_value,
            "change": change,
            "unit": latest.get("UNIT_NAME", "")
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except Exception as e:
        return json.dumps({
            "stat_code": stat_code,
            "error": f"get_ecos_indicator 실패: {str(e)}"
        }, ensure_ascii=False, indent=2)


@tool
def get_korea_macro_indicators() -> str:
    """
    주요 한국 경제지표 일괄 조회.
    
    지표:
    - 소비자물가지수 (CPI)
    - 통화량 (M2)
    - 환율 (USD/KRW)
    - 코스피 지수
    
    Returns:
        JSON 형식 통합 데이터
    """
    indicators = {
        "cpi": ("901Y009", "0"),            # 소비자물가지수 ✅
        "m2": ("101Y002", "BBGA00"),        # 통화량 M2 ✅
        # 기준금리, 실업률, 산업생산은 다른 주기 필요 (연간/분기)
    }
    
    results = {}
    
    for key, (stat_code, item_code) in indicators.items():
        try:
            result_str = get_ecos_indicator.invoke({
                "stat_code": stat_code,
                "item_code": item_code,
                "months": 6
            })
            result = json.loads(result_str)
            
            if "error" not in result:
                results[key] = {
                    "value": result.get("latest_value"),
                    "date": result.get("latest_date"),
                    "change": result.get("change"),
                    "unit": result.get("unit"),
                    "name": result.get("stat_name")
                }
            else:
                results[key] = {"error": result.get("error")}
        except Exception as e:
            results[key] = {"error": str(e)}
    
    # 기준금리는 별도 조회 (일별 데이터)
    try:
        import requests
        api_key = os.getenv("ECOS_API_KEY")
        
        if api_key:
            # 한국은행 기준금리 (일별 통계)
            end_date = datetime.now().strftime("%Y%m%d")
            start_date = (datetime.now() - timedelta(days=90)).strftime("%Y%m%d")
            
            url = f"https://ecos.bok.or.kr/api/StatisticSearch/{api_key}/json/kr/1/10/722Y001/D/{start_date}/{end_date}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "StatisticSearch" in data:
                    rows = data["StatisticSearch"].get("row", [])
                    if len(rows) > 0:
                        latest = rows[-1]
                        results["base_rate"] = {
                            "value": float(latest.get("DATA_VALUE", 0)),
                            "date": latest.get("TIME", ""),
                            "unit": latest.get("UNIT_NAME", "%"),
                            "name": "한국은행 기준금리"
                        }
    except:
        pass
    
    return json.dumps(results, ensure_ascii=False, indent=2)
