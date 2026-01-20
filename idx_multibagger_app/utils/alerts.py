"""
Alert system for IDX Multibagger Stock Screener
Generates alerts when stocks enter/exit multibagger board or when FCA appears
"""

from datetime import datetime
from typing import List, Dict


class Alert:
    """Represents a single alert event."""
    
    def __init__(self, stock_code: str, alert_type: str, reason: str, timestamp: str = None):
        self.stock_code = stock_code
        self.alert_type = alert_type  # 'ENTER', 'EXIT', 'FCA', 'BREAKDOWN'
        self.reason = reason
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self):
        return {
            'stock_code': self.stock_code,
            'alert_type': self.alert_type,
            'reason': self.reason,
            'timestamp': self.timestamp
        }


class AlertManager:
    """Manages alert generation and tracking."""
    
    def __init__(self):
        self.threshold_enter = 6  # Minimum score to enter multibagger board
        self.threshold_exit = 4   # Minimum score to stay on board
        self.previous_scores = {}  # Track previous scores for comparison
        self.alerts_history = []   # Store all alerts
    
    def generate_alerts(self, current_rankings: List[Dict], previous_rankings: List[Dict] = None):
        """
        Generate alerts based on current and previous rankings.
        
        Args:
            current_rankings: List of dicts with stock_code, total_score, etc.
            previous_rankings: Previous rankings for comparison (optional)
        """
        alerts = []
        
        # Convert previous rankings to dict for easy lookup
        prev_scores = {}
        if previous_rankings:
            for stock in previous_rankings:
                prev_scores[stock.get('stock_code')] = stock.get('total_score', 0)
        
        # Create current scores dict
        current_scores = {}
        for stock in current_rankings:
            code = stock.get('stock_code')
            score = stock.get('total_score')
            if score is not None:
                current_scores[code] = score
        
        # Check for ENTER alerts (score crosses threshold upward)
        for stock in current_rankings:
            code = stock.get('stock_code')
            current_score = stock.get('total_score')
            
            if current_score is None:
                continue
            
            prev_score = prev_scores.get(code, 0)
            
            # Enter board: current score >= threshold_enter and previous < threshold_enter
            if current_score >= self.threshold_enter and prev_score < self.threshold_enter:
                reason = f"Score increased from {prev_score} to {current_score} (crossed entry threshold)"
                alerts.append(Alert(code, 'ENTER', reason))
            
            # Exit board: current score < threshold_exit and previous >= threshold_exit
            elif current_score < self.threshold_exit and prev_score >= self.threshold_exit:
                reason = f"Score dropped from {prev_score} to {current_score} (below exit threshold)"
                alerts.append(Alert(code, 'EXIT', reason))
            
            # Check for FCA detection
            if stock.get('fca_detected', False):
                reason = "FCA (Foreign Capital Alert) detected"
                alerts.append(Alert(code, 'FCA', reason))
            
            # Check for technical breakdown
            if stock.get('technical_breakdown', False):
                reason = "Weekly technical breakdown detected"
                alerts.append(Alert(code, 'BREAKDOWN', reason))
        
        # Store alerts in history
        self.alerts_history.extend(alerts)
        
        # Update previous scores
        self.previous_scores = current_scores.copy()
        
        return alerts
    
    def get_recent_alerts(self, limit: int = 10):
        """Get most recent alerts."""
        return self.alerts_history[-limit:] if self.alerts_history else []
    
    def clear_history(self):
        """Clear alert history."""
        self.alerts_history = []
        self.previous_scores = {}


def format_alert_for_display(alert: Alert) -> str:
    """Format alert for display in UI."""
    alert_type_icons = {
        'ENTER': '🟢',
        'EXIT': '🔴',
        'FCA': '🔵',
        'BREAKDOWN': '⚠️'
    }
    icon = alert_type_icons.get(alert.alert_type, '📢')
    return f"{icon} [{alert.stock_code}] {alert.alert_type}: {alert.reason} ({alert.timestamp})"
