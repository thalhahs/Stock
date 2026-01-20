# IDX Multibagger Stock Screener

A simple web application for screening and monitoring potential multibagger stocks in the Indonesian Stock Exchange (IDX/IHSG).

## 🎯 Purpose

This is a **decision-support screening dashboard**, NOT a trading bot. It helps identify and rank stocks with potential for significant gains (6-12 months horizon) based on:

- **Fundamental Analysis**: Financial health indicators
- **Technical Analysis**: Weekly price and volume patterns
- **Volume Behavior**: Liquidity and volume trends
- **News & Sentiment**: Rule-based keyword flags and FCA detection

## ⚠️ Disclaimer

**This tool is for educational purposes only.**

- It does NOT provide buy/sell advice
- It does NOT guarantee investment returns
- Always conduct your own research before making investment decisions
- Past performance does not guarantee future results
- Stock investments carry risk of loss

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. **Navigate to the project directory:**
   ```bash
   cd idx_multibagger_app
   ```

2. **Install required packages:**
   ```bash
   pip install streamlit pandas
   ```

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```

4. **Open your browser:**
   The app will automatically open at `http://localhost:8501`

## 📁 Project Structure

```
idx_multibagger_app/
│
├── app.py                # Main Streamlit application
├── screener.py           # Screening & scoring logic
├── data/
│   ├── fundamentals.csv  # Fundamental financial data
│   ├── prices.csv        # Price and technical indicators
│   └── news_flags.csv    # News sentiment and FCA flags
├── utils/
│   ├── scoring.py        # Score calculation functions
│   └── alerts.py         # Alert generation system
└── README.md             # This file
```

## 📊 Data Files

### fundamentals.csv

Contains fundamental financial data for each stock.

**Required columns:**
- `stock_code`: Stock ticker code (e.g., "BBRI")
- `eps`: Earnings per share (positive number)
- `net_income`: Net income in latest year (positive number)
- `loss_3years`: Boolean - True if 3 consecutive years of loss
- `der`: Debt-to-Equity Ratio

**Example:**
```csv
stock_code,eps,net_income,loss_3years,der
BBRI,150,1000000000000,False,1.5
BBCA,250,1500000000000,False,1.2
```

### prices.csv

Contains price and technical indicator data.

**Required columns:**
- `stock_code`: Stock ticker code
- `current_price`: Current stock price
- `price_above_ma20`: Boolean - Price above 20-week moving average
- `higher_low`: Boolean - Higher low / base structure pattern
- `volume_trend`: Boolean - Volume MA5 > MA20 weekly
- `long_downtrend`: Boolean - Long downtrend detected (auto-reject flag)
- `one_day_spike`: Boolean - One-day volume spike detected
- `gradual_increase`: Boolean - Gradual weekly volume increase
- `low_liquidity`: Boolean - Low liquidity flag

**Example:**
```csv
stock_code,current_price,price_above_ma20,higher_low,volume_trend,long_downtrend,one_day_spike,gradual_increase,low_liquidity
BBRI,5000,True,True,True,False,False,True,False
```

### news_flags.csv

Contains news sentiment and FCA (Foreign Capital Alert) flags.

**Required columns:**
- `stock_code`: Stock ticker code
- `positive_keywords`: Count of positive keywords ("contract", "expansion", "project")
- `negative_keywords`: Count of negative keywords ("rights issue", "dilution")
- `fca_detected`: Boolean - FCA detected (Foreign Capital Alert)

**Example:**
```csv
stock_code,positive_keywords,negative_keywords,fca_detected
BBRI,2,0,False
BBCA,1,0,True
```

## 🧮 Scoring Model

### Fundamental Score (0-4 points)

- **+1 point**: EPS positive
- **+1 point**: Net income positive (latest year)
- **+1 point**: Not 3 consecutive years of loss
- **+1 point**: DER ≤ 2
- **Auto-reject**: If 3 consecutive years of loss

### Technical Score (0-3 points)

- **+1 point**: Price > MA20 weekly
- **+1 point**: Higher low / base structure
- **+1 point**: Volume MA5 > MA20 weekly
- **Auto-reject**: Long downtrend detected

### Volume Score (Variable)

- **+1 point**: Gradual weekly volume increase
- **+1 point**: Not low liquidity
- **-1 point**: One-day volume spike

### News Score (Variable)

- **+1 point**: Each positive keyword ("contract", "expansion", "project")
- **-2 points**: Each negative keyword ("rights issue", "dilution")

### Total Score

```
Total Score = Fundamental Score + Technical Score + Volume Score + News Score
```

Stocks are ranked by **Total Score** (descending). Stocks with auto-reject flags are excluded from rankings.

## 🚨 Alert System

Alerts are generated when:

1. **ENTER Board**: Stock score crosses entry threshold upward
2. **EXIT Board**: Stock score drops below exit threshold
3. **FCA Detected**: Foreign Capital Alert flag appears
4. **BREAKDOWN**: Weekly technical breakdown detected

Alerts include:
- Stock code
- Alert type
- Reason
- Timestamp

## 📈 Features

### Main Dashboard

- **Rankings Table**: Ranked list of all screened stocks with scores
- **Score Breakdown**: Detailed view of each scoring component
- **Risk Flags**: HIGH/MEDIUM/LOW risk classification
- **Phase Indicators**: Early Phase vs Post Discovery (FCA-based)
- **Chart Links**: Quick links to TradingView and Yahoo Finance

### Filters

- Minimum score threshold
- Risk level filter
- Phase filter
- Show/hide rejected stocks

### Stock Details

- Detailed breakdown of all metrics
- Component scores
- Fundamental, technical, and volume metrics
- News sentiment analysis

## 🔄 Updating Data

### Manual Update

1. **Edit CSV files** in the `/data` directory
2. **Click "Refresh Data"** button in the sidebar
3. Rankings and alerts will update automatically

### Data Sources

You can populate CSV files from:
- Company financial reports (fundamentals)
- TradingView or other charting platforms (prices)
- News articles and public announcements (news flags)

**Note**: This application does not include automated data fetching. You need to manually update CSV files or build your own data pipeline.

## 🔧 Configuration

### Alert Thresholds

Adjustable in the sidebar:
- **Entry Threshold**: Minimum score to enter multibagger board (default: 6)
- **Exit Threshold**: Minimum score to stay on board (default: 4)

### Risk Classification

Stocks are classified as:
- **LOW RISK**: 0-1 risk factors
- **MEDIUM RISK**: 2 risk factors
- **HIGH RISK**: 3+ risk factors

Risk factors include:
- Low liquidity
- High DER (>3)
- One-day volume spike
- Negative EPS

## 🐛 Troubleshooting

### "No stock data available"

- Ensure CSV files exist in `/data` directory
- Check that CSV files have correct column names
- Verify CSV files are properly formatted (no extra commas, quotes)

### Import errors

- Make sure all dependencies are installed: `pip install streamlit pandas`
- Check that you're in the correct directory when running the app

### Scores showing as "Rejected"

- Check if stock has `loss_3years=True` (auto-reject)
- Check if stock has `long_downtrend=True` (auto-reject)
- Verify data format in CSV files

## 📝 Notes

- **No Real-time Data**: This tool uses static CSV data. Update regularly for best results.
- **No Trading Advice**: This is a screening tool, not financial advice.
- **Educational Purpose**: Designed for learning and research, not for making actual trades.
- **Free to Use**: No paid APIs required. Works entirely locally.

## 🤝 Contributing

Feel free to:
- Improve scoring algorithms
- Add new screening criteria
- Enhance UI/UX
- Report bugs or issues

## 📄 License

This project is provided as-is for educational purposes.

---

**Remember**: Always do your own research and consult with financial professionals before making investment decisions. This tool is a helper, not a replacement for thorough analysis.
