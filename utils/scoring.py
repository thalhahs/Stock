"""
Scoring module for IDX Multibagger Stock Screener
Calculates scores based on fundamental, technical, volume, and news metrics
"""


def calculate_fundamental_score(stock_data):
    """
    Calculate fundamental score based on financial health indicators.
    
    Args:
        stock_data: dict with keys: eps, net_income, loss_3years, der
        
    Returns:
        int: Fundamental score (0-4) or -999 if auto-reject
    """
    score = 0
    
    # Check for auto-reject condition: 3 consecutive years of loss
    if stock_data.get('loss_3years', False):
        return -999  # Auto-reject
    
    # EPS positive?
    if stock_data.get('eps', 0) > 0:
        score += 1
    
    # Net income positive in latest year?
    if stock_data.get('net_income', 0) > 0:
        score += 1
    
    # Not loss 3 consecutive years? (already checked above, but double-check)
    if not stock_data.get('loss_3years', True):
        score += 1
    
    # DER <= 2?
    der = stock_data.get('der', 999)
    if der <= 2:
        score += 1
    
    return score


def calculate_technical_score(price_data):
    """
    Calculate technical score based on weekly price and volume patterns.
    
    Args:
        price_data: dict with keys: price_above_ma20, higher_low, volume_trend
        
    Returns:
        int: Technical score (0-3) or -999 if auto-reject
    """
    score = 0
    
    # Check for long downtrend (auto-reject)
    if price_data.get('long_downtrend', False):
        return -999
    
    # Price > MA20 weekly?
    if price_data.get('price_above_ma20', False):
        score += 1
    
    # Higher low / base structure?
    if price_data.get('higher_low', False):
        score += 1
    
    # Volume MA5 > MA20 weekly?
    if price_data.get('volume_trend', False):
        score += 1
    
    return score


def calculate_volume_score(volume_data):
    """
    Calculate volume score based on liquidity and volume patterns.
    
    Args:
        volume_data: dict with keys: one_day_spike, gradual_increase, low_liquidity
        
    Returns:
        int: Volume score (0-2) with flags for risk
    """
    score = 0
    
    # Avoid one-day spike (penalty)
    if volume_data.get('one_day_spike', False):
        score -= 1
    
    # Prefer gradual weekly volume increase
    if volume_data.get('gradual_increase', False):
        score += 1
    
    # Low liquidity stocks flagged but still scored
    if not volume_data.get('low_liquidity', True):
        score += 1
    
    return score


def calculate_news_score(news_data):
    """
    Calculate news score based on keyword flags (rule-based).
    
    Args:
        news_data: dict with keys: positive_keywords, negative_keywords, fca_detected
        
    Returns:
        int: News score (can be negative)
    """
    score = 0
    
    # Positive keywords: "contract", "expansion", "project"
    positive_count = news_data.get('positive_keywords', 0)
    score += positive_count
    
    # Negative keywords: "rights issue", "dilution"
    negative_count = news_data.get('negative_keywords', 0)
    score -= (negative_count * 2)  # -2 per negative keyword
    
    return score


def calculate_total_score(fundamental_score, technical_score, volume_score, news_score):
    """
    Calculate total score for ranking.
    
    Args:
        fundamental_score: int
        technical_score: int
        volume_score: int
        news_score: int
        
    Returns:
        int: Total score, or None if any component is auto-rejected
    """
    # If any component is auto-rejected, return None
    if fundamental_score == -999 or technical_score == -999:
        return None
    
    return fundamental_score + technical_score + volume_score + news_score


def get_risk_flag(stock_data, price_data, volume_data):
    """
    Determine overall risk flag for a stock.
    
    Returns:
        str: 'HIGH RISK', 'MEDIUM RISK', or 'LOW RISK'
    """
    risk_factors = 0
    
    # Low liquidity is high risk
    if volume_data.get('low_liquidity', False):
        risk_factors += 2
    
    # High DER is risky
    if stock_data.get('der', 0) > 3:
        risk_factors += 1
    
    # One-day volume spike is risky
    if volume_data.get('one_day_spike', False):
        risk_factors += 1
    
    # Loss history (but not 3 consecutive)
    if stock_data.get('eps', 0) <= 0:
        risk_factors += 1
    
    if risk_factors >= 3:
        return 'HIGH RISK'
    elif risk_factors >= 2:
        return 'MEDIUM RISK'
    else:
        return 'LOW RISK'
