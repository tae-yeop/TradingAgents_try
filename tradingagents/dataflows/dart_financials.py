"""
DART (전자공시시스템) Financial Statement Module
한국 기업 재무제표 수집 모듈

OpenDartReader를 사용하여 DART에서 재무제표 데이터 수집
"""

from typing import Optional, Dict, Any
import pandas as pd
from functools import lru_cache


def get_dart_api_key() -> Optional[str]:
    """
    Get DART API key from environment variable
    
    Returns:
        DART API key or None if not set
    """
    import os
    return os.getenv('DART_API_KEY')


@lru_cache(maxsize=100)
def get_dart_financials(stock_code: str, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """
    Get financial statements from DART (전자공시시스템)
    
    Args:
        stock_code: Korean stock code (e.g., '005930' for Samsung)
        year: Target year (default: current year)
    
    Returns:
        Dictionary with financial data or None if not available
    """
    try:
        import OpenDartReader
        from datetime import datetime
        
        api_key = get_dart_api_key()
        if not api_key:
            print("Warning: DART_API_KEY not found in environment variables")
            return None
        
        dart = OpenDartReader(api_key)
        
        if year is None:
            year = datetime.now().year
        
        # Get financial statements
        # fs.extract: Financial Statement Extract
        # 'CFS': Consolidated Financial Statement (연결재무제표)
        # 'OFS': Separate Financial Statement (별도재무제표)
        
        result = {}
        
        try:
            # Get consolidated financial statements (usually preferred)
            fs = dart.finstate(stock_code, year, reprt_code='11011')  # 사업보고서
            
            if fs is not None and not fs.empty:
                result['financial_statements'] = fs
                result['has_data'] = True
            else:
                result['has_data'] = False
                
        except Exception as e:
            print(f"Could not fetch DART financial data: {e}")
            result['has_data'] = False
        
        return result
        
    except ImportError:
        print("OpenDartReader not installed. Install with: pip install opendartreader")
        return None
    except Exception as e:
        print(f"Error fetching DART data: {e}")
        return None


def format_dart_financials(stock_code: str, company_name: str, year: Optional[int] = None) -> str:
    """
    Format DART financial data into readable report
    
    Args:
        stock_code: Korean stock code
        company_name: Company name
        year: Target year
    
    Returns:
        Formatted financial report string
    """
    from datetime import datetime
    
    if year is None:
        year = datetime.now().year
    
    dart_data = get_dart_financials(stock_code, year)
    
    if dart_data is None:
        return """
## DART Financial Statements

**Status**: DART API not configured
- Set DART_API_KEY environment variable to enable
- Get API key from: https://opendart.fss.or.kr/
"""
    
    if not dart_data.get('has_data', False):
        return f"""
## DART Financial Statements

**Status**: No data available for {company_name} ({stock_code})
- Year: {year}
- Note: Data may not be available for recent periods or certain companies
"""
    
    fs = dart_data['financial_statements']
    
    # Extract key financial metrics
    report = f"""
## DART Financial Statements ({year})

**Company**: {company_name} ({stock_code})
**Data Source**: DART (전자공시시스템)
**Report Type**: Annual Business Report (사업보고서)

### Key Financial Metrics

"""
    
    try:
        # Common account names (in Korean)
        key_items = [
            ('자산총계', 'Total Assets'),
            ('부채총계', 'Total Liabilities'),
            ('자본총계', 'Total Equity'),
            ('매출액', 'Revenue'),
            ('영업이익', 'Operating Income'),
            ('당기순이익', 'Net Income'),
        ]
        
        for korean_name, english_name in key_items:
            if korean_name in fs['account_nm'].values:
                value = fs[fs['account_nm'] == korean_name]['thstrm_amount'].iloc[0]
                try:
                    value_num = float(value.replace(',', '')) if isinstance(value, str) else float(value)
                    report += f"- **{english_name} ({korean_name})**: {value_num:,.0f} KRW\n"
                except:
                    report += f"- **{english_name} ({korean_name})**: {value}\n"
        
        report += "\n### Financial Ratios\n\n"
        
        # Calculate basic ratios if data available
        try:
            assets = float(fs[fs['account_nm'] == '자산총계']['thstrm_amount'].iloc[0].replace(',', ''))
            liabilities = float(fs[fs['account_nm'] == '부채총계']['thstrm_amount'].iloc[0].replace(',', ''))
            equity = float(fs[fs['account_nm'] == '자본총계']['thstrm_amount'].iloc[0].replace(',', ''))
            
            debt_ratio = (liabilities / equity) * 100
            report += f"- **Debt-to-Equity Ratio**: {debt_ratio:.2f}%\n"
            
            equity_ratio = (equity / assets) * 100
            report += f"- **Equity Ratio**: {equity_ratio:.2f}%\n"
            
        except:
            report += "- Ratios could not be calculated\n"
        
    except Exception as e:
        report += f"\nError formatting financial data: {e}\n"
    
    report += f"""

**Note**: For detailed financial statements, visit:
- DART Website: https://dart.fss.or.kr/
- Search for company: {company_name} ({stock_code})
"""
    
    return report


def get_korea_fundamentals_with_dart(ticker: str, curr_date: Optional[str] = None) -> str:
    """
    Enhanced version of get_korea_fundamentals with DART integration
    
    Args:
        ticker: Korean stock ticker (e.g., '005930.KS')
        curr_date: Optional date for reference
    
    Returns:
        Comprehensive report with DART financial data
    """
    from tradingagents.dataflows.korea_data import (
        is_korean_stock, 
        get_korea_stock_code, 
        get_korea_fundamentals,
        _get_company_name_fast
    )
    
    if not is_korean_stock(ticker):
        return "Error: This function only supports Korean stocks (.KS or .KQ)"
    
    # Get basic fundamentals first
    basic_report = get_korea_fundamentals(ticker, curr_date)
    
    # Add DART financial data
    stock_code = get_korea_stock_code(ticker)
    company_name = _get_company_name_fast(stock_code) or stock_code
    
    dart_report = format_dart_financials(stock_code, company_name)
    
    # Combine reports
    combined_report = basic_report + "\n\n" + dart_report
    
    return combined_report


# Example usage and testing
if __name__ == "__main__":
    import os
    
    # Test DART API
    print("=" * 80)
    print("DART Financial Statements Module Test")
    print("=" * 80)
    print()
    
    api_key = get_dart_api_key()
    if api_key:
        print(f"✅ DART API Key found: {api_key[:10]}...")
    else:
        print("❌ DART API Key not found")
        print("   Set it with: export DART_API_KEY=your_api_key")
        print("   Get API key from: https://opendart.fss.or.kr/")
    
    print()
    
    # Test with Samsung Electronics
    print("Testing with 삼성전자 (005930)...")
    print()
    
    report = format_dart_financials('005930', '삼성전자', 2024)
    print(report)
