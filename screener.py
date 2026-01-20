"""
Main screening module for IDX Multibagger Stock Screener
Loads data and applies screening logic to rank stocks
"""

import pandas as pd
import os
import sys
from typing import List, Dict, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.scoring import (
    calculate_fundamental_score,
    calculate_technical_score,
    calculate_volume_score,
    calculate_news_score,
    calculate_total_score,
    get_risk_flag
)


class StockScreener:
    """Main screener class that processes and ranks stocks."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.fundamentals_df = None
        self.prices_df = None
        self.news_df = None
    
    def load_data(self):
        """Load data from CSV files."""
        try:
            fundamentals_path = os.path.join(self.data_dir, "fundamentals.csv")
            prices_path = os.path.join(self.data_dir, "prices.csv")
            news_path = os.path.join(self.data_dir, "news_flags.csv")
            
            if os.path.exists(fundamentals_path):
                self.fundamentals_df = pd.read_csv(fundamentals_path)
            else:
                self.fundamentals_df = pd.DataFrame()
            
            if os.path.exists(prices_path):
                self.prices_df = pd.read_csv(prices_path)
            else:
                self.prices_df = pd.DataFrame()
            
            if os.path.exists(news_path):
                self.news_df = pd.read_csv(news_path)
            else:
                self.news_df = pd.DataFrame()
        
        except Exception as e:
            print(f"Error loading data: {e}")
            self.fundamentals_df = pd.DataFrame()
            self.prices_df = pd.DataFrame()
            self.news_df = pd.DataFrame()
    
    def get_stock_data(self, stock_code: str) -> Dict:
        """
        Get all data for a single stock.
        
        Returns dict with:
        - fundamental_data
        - price_data
        - volume_data
        - news_data
        """
        # Get fundamental data
        fundamental_data = {}
        if not self.fundamentals_df.empty:
            fund_row = self.fundamentals_df[self.fundamentals_df['stock_code'] == stock_code]
            if not fund_row.empty:
                row = fund_row.iloc[0]
                fundamental_data = {
                    'eps': float(row.get('eps', 0)),
                    'net_income': float(row.get('net_income', 0)),
                    'loss_3years': bool(row.get('loss_3years', False)),
                    'der': float(row.get('der', 999))
                }
            else:
                fundamental_data = {
                    'eps': 0,
                    'net_income': 0,
                    'loss_3years': False,
                    'der': 999
                }
        else:
            fundamental_data = {
                'eps': 0,
                'net_income': 0,
                'loss_3years': False,
                'der': 999
            }
        
        # Get price/technical data
        price_data = {}
        if not self.prices_df.empty:
            price_row = self.prices_df[self.prices_df['stock_code'] == stock_code]
            if not price_row.empty:
                row = price_row.iloc[0]
                price_data = {
                    'price_above_ma20': bool(row.get('price_above_ma20', False)),
                    'higher_low': bool(row.get('higher_low', False)),
                    'volume_trend': bool(row.get('volume_trend', False)),
                    'long_downtrend': bool(row.get('long_downtrend', False)),
                    'current_price': float(row.get('current_price', 0))
                }
            else:
                price_data = {
                    'price_above_ma20': False,
                    'higher_low': False,
                    'volume_trend': False,
                    'long_downtrend': False,
                    'current_price': 0
                }
        else:
            price_data = {
                'price_above_ma20': False,
                'higher_low': False,
                'volume_trend': False,
                'long_downtrend': False,
                'current_price': 0
            }
        
        # Extract volume data from price data
        volume_data = {}
        if not self.prices_df.empty:
            price_row = self.prices_df[self.prices_df['stock_code'] == stock_code]
            if not price_row.empty:
                row = price_row.iloc[0]
                volume_data = {
                    'one_day_spike': bool(row.get('one_day_spike', False)),
                    'gradual_increase': bool(row.get('gradual_increase', False)),
                    'low_liquidity': bool(row.get('low_liquidity', False))
                }
            else:
                volume_data = {
                    'one_day_spike': False,
                    'gradual_increase': False,
                    'low_liquidity': True
                }
        else:
            volume_data = {
                'one_day_spike': False,
                'gradual_increase': False,
                'low_liquidity': True
            }
        
        # Get news data
        news_data = {}
        fca_detected = False
        if not self.news_df.empty:
            news_row = self.news_df[self.news_df['stock_code'] == stock_code]
            if not news_row.empty:
                row = news_row.iloc[0]
                news_data = {
                    'positive_keywords': int(row.get('positive_keywords', 0)),
                    'negative_keywords': int(row.get('negative_keywords', 0))
                }
                fca_detected = bool(row.get('fca_detected', False))
            else:
                news_data = {
                    'positive_keywords': 0,
                    'negative_keywords': 0
                }
        else:
            news_data = {
                'positive_keywords': 0,
                'negative_keywords': 0
            }
        
        return {
            'fundamental_data': fundamental_data,
            'price_data': price_data,
            'volume_data': volume_data,
            'news_data': news_data,
            'fca_detected': fca_detected
        }
    
    def screen_all_stocks(self) -> List[Dict]:
        """
        Screen all stocks and return ranked list.
        
        Returns:
            List of dicts with stock_code, scores, and ranking info
        """
        results = []
        
        # Get list of all unique stock codes from all data sources
        stock_codes = set()
        
        if not self.fundamentals_df.empty:
            stock_codes.update(self.fundamentals_df['stock_code'].unique())
        
        if not self.prices_df.empty:
            stock_codes.update(self.prices_df['stock_code'].unique())
        
        if not self.news_df.empty:
            stock_codes.update(self.news_df['stock_code'].unique())
        
        if not stock_codes:
            return results
        
        # Process each stock
        for stock_code in stock_codes:
            data = self.get_stock_data(stock_code)
            
            # Calculate scores
            fund_score = calculate_fundamental_score(data['fundamental_data'])
            tech_score = calculate_technical_score(data['price_data'])
            vol_score = calculate_volume_score(data['volume_data'])
            news_score = calculate_news_score(data['news_data'])
            
            # Calculate total score
            total_score = calculate_total_score(fund_score, tech_score, vol_score, news_score)
            
            # Get risk flag
            risk_flag = get_risk_flag(
                data['fundamental_data'],
                data['price_data'],
                data['volume_data']
            )
            
            # Determine phase (FCA-based)
            phase = "Early Phase"
            if data['fca_detected']:
                phase = "Post Discovery"
            
            # Check for technical breakdown
            technical_breakdown = data['price_data'].get('long_downtrend', False)
            
            # Build result dict
            result = {
                'stock_code': stock_code,
                'total_score': total_score,
                'fundamental_score': fund_score,
                'technical_score': tech_score,
                'volume_score': vol_score,
                'news_score': news_score,
                'risk_flag': risk_flag,
                'phase': phase,
                'fca_detected': data['fca_detected'],
                'technical_breakdown': technical_breakdown,
                'current_price': data['price_data'].get('current_price', 0),
                'eps': data['fundamental_data'].get('eps', 0),
                'der': data['fundamental_data'].get('der', 0)
            }
            
            results.append(result)
        
        # Sort by total score (descending), excluding None scores
        results.sort(key=lambda x: (x['total_score'] is None, x['total_score'] or -999), reverse=True)
        
        # Add rank
        for i, result in enumerate(results, 1):
            result['rank'] = i
        
        return results
    
    def get_stock_breakdown(self, stock_code: str) -> Dict:
        """Get detailed breakdown for a single stock."""
        data = self.get_stock_data(stock_code)
        
        fund_score = calculate_fundamental_score(data['fundamental_data'])
        tech_score = calculate_technical_score(data['price_data'])
        vol_score = calculate_volume_score(data['volume_data'])
        news_score = calculate_news_score(data['news_data'])
        total_score = calculate_total_score(fund_score, tech_score, vol_score, news_score)
        
        return {
            'stock_code': stock_code,
            'total_score': total_score,
            'fundamental_score': fund_score,
            'technical_score': tech_score,
            'volume_score': vol_score,
            'news_score': news_score,
            'fundamental_data': data['fundamental_data'],
            'price_data': data['price_data'],
            'volume_data': data['volume_data'],
            'news_data': data['news_data'],
            'fca_detected': data['fca_detected']
        }
