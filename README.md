# Kotak Neo Portfolio Manager v2

A comprehensive Python application for managing your stock portfolio using the **Kotak Neo API v2** with TOTP authentication. This tool provides real-time portfolio tracking, performance analysis, and automated buy/sell alerts.

## Features

- 🔐 **TOTP Authentication**: Secure login using Time-based One-Time Password
- 📊 **Real-time Portfolio Tracking**: Live portfolio monitoring with current prices
- 📈 **Performance Analysis**: Individual stock performance with intelligent buy/sell recommendations
- 🚨 **Smart Price Alerts**: Automated notifications for price highs/lows and significant movements
- 📧 **Email Notifications**: Get alerts via email when stocks reach key levels
- 💰 **Account Limits**: Real-time cash, margin, and collateral tracking
- 📋 **Comprehensive Reports**: Detailed portfolio reports with P&L analysis
- ⏰ **Continuous Monitoring**: Background monitoring with live price updates

## Installation

1. **Clone or download this repository**

2. **Run the setup script**:
   ```bash
   python setup.py
   ```

   This will:
   - Install required Python packages
   - Set up configuration with your Kotak Neo API credentials
   - Configure email notifications

3. **Manual installation** (if setup script fails):
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### Kotak Neo API v2 Credentials

You'll need to obtain these from your Kotak Neo account:

- **Access Token**: Get from NEO App → Invest → Trade API → API Dashboard
- **Mobile Number**: Your registered mobile number (with +91 prefix)
- **UCC**: Your Unique Client Code (Client ID)
- **MPIN**: Your 6-digit MPIN
- **TOTP**: Setup Google/Microsoft Authenticator app

### Email Notifications (Optional)

For email alerts, you'll need:
- Gmail account with App Password enabled
- Recipient email address for notifications

## Usage

### Basic Usage

```bash
python kotak_portfolio_manager.py
```

This will:
1. Prompt for TOTP from your authenticator app
2. Login to Kotak Neo API v2 (TOTP → MPIN validation)
3. Fetch your current portfolio and account limits
4. Display comprehensive portfolio analysis
5. Ask if you want to start continuous monitoring

### Testing Individual APIs

```bash
python test_api.py
```

This allows you to test individual API endpoints step by step.

### Features Explained

#### 1. Real-time Portfolio Analysis
- Shows current holdings with live P&L
- Calculates total portfolio performance
- Displays account limits (cash, margin, collateral)
- Provides individual stock analysis with current market prices

#### 2. Intelligent Stock Recommendations
- **CONSIDER_SELL**: When profit exceeds threshold (default: 10%)
- **REVIEW_SELL**: When loss exceeds threshold (default: -5%)
- **HOLD**: For stocks within normal range
- Real-time price updates for accurate recommendations

#### 3. Advanced Price Alerts
- Tracks highest and lowest prices for each stock
- Monitors significant price movements (default: 5% change)
- Sends alerts when stocks reach new highs (sell opportunity)
- Sends alerts when stocks drop to new lows (buy opportunity)
- Volume spike detection for unusual trading activity

#### 4. Continuous Live Monitoring
- Real-time price updates using live quotes API
- Background monitoring with customizable intervals (default: 15 minutes)
- Live account balance and margin tracking
- Immediate notifications for important market events

### Sample Output

```
Kotak Neo Portfolio Manager v2
========================================
Enter TOTP from your authenticator app: 123456
🔐 Logging in...
✅ Login successful!
📊 Fetching portfolio...
✅ Portfolio loaded with 5 holdings

================================================================================
KOTAK PORTFOLIO REPORT
================================================================================
Generated: 2025-01-15 10:30:00

PORTFOLIO SUMMARY:
----------------------------------------
Total Investment: ₹1,50,000.00
Current Value: ₹1,65,250.00
Total P&L: ₹15,250.00 (+10.17%)

INDIVIDUAL STOCK ANALYSIS:
----------------------------------------
Symbol: RELIANCE
  Quantity: 10
  Avg Price: ₹2,450.00
  Current Price: ₹2,650.00
  P&L: ₹2,000.00 (+8.16%)
  Action: HOLD
  Reason: PnL of 8.16% within normal range

Symbol: TCS
  Quantity: 5
  Avg Price: ₹3,200.00
  Current Price: ₹3,650.00
  P&L: ₹2,250.00 (+14.06%)
  Action: CONSIDER_SELL
  Reason: Profit of 14.06% exceeds threshold of 10%
```

## Configuration File Structure

The `config.json` file contains four main sections:

### Credentials (API v2)
```json
{
  "credentials": {
    "access_token": "YOUR_ACCESS_TOKEN",
    "mobile_number": "+91XXXXXXXXXX",
    "ucc": "YOUR_CLIENT_CODE",
    "mpin": "YOUR_MPIN"
  }
}
```

### Notifications
```json
{
  "notification": {
    "email_enabled": true,
    "email_smtp": "smtp.gmail.com",
    "email_port": 587,
    "email_user": "your_email@gmail.com",
    "email_password": "your_app_password",
    "notification_email": "recipient@gmail.com"
  }
}
```

### Trading Parameters
```json
{
  "trading": {
    "profit_threshold": 10.0,
    "loss_threshold": -5.0,
    "price_change_threshold": 5.0
  },
  "alerts": {
    "high_threshold_percent": 5.0,
    "low_threshold_percent": 5.0,
    "volume_spike_threshold": 50.0
  }
}
```

## Security Notes

⚠️ **Important Security Considerations:**

1. **Keep your `config.json` file secure** - Never share or commit it to version control
2. **Use Gmail App Passwords** - Regular Gmail passwords won't work for SMTP
3. **Monitor API usage** - Be aware of Kotak Neo API rate limits
4. **Test in UAT first** - Use "uat" environment for testing before production

## Troubleshooting

### Common Issues

1. **TOTP Login Failed**
   - Ensure device time is synced (enable automatic time)
   - Use the latest 6-digit TOTP from your authenticator app
   - Check if TOTP is registered correctly in NEO dashboard
   - Verify access token is correct and not reset

2. **MPIN Validation Failed**
   - Verify your 6-digit MPIN is correct
   - Check if MPIN needs to be reset
   - Ensure mobile number includes +91 prefix

3. **API Rate Limits**
   - Kotak Neo API v2 has 10 requests/second limit
   - Reduce monitoring frequency if hitting limits
   - Check for proper error handling in logs

4. **Portfolio/Quotes Data Issues**
   - Ensure markets are open for live quotes
   - Check if you have active holdings
   - Verify instrument tokens are correct
   - Review API permissions in NEO dashboard

5. **Installation Issues**
   - Ensure Python 3.8+ is installed
   - Remove neo-api-client dependency (not needed for v2)
   - Use virtual environment to avoid conflicts

### Log Files

The application creates a log file `kotak_portfolio.log` with detailed information about:
- Login attempts
- API calls
- Error messages
- Alert notifications

## Dependencies

- `requests`: HTTP library for direct API calls
- `pandas`: Data manipulation and analysis (optional)
- `numpy`: Numerical computations (optional)
- `python-dotenv`: Environment variable management (optional)

**Note**: This implementation uses direct REST API calls to Kotak Neo API v2, not the SDK.

## API Documentation Reference

This implementation follows the official Kotak Neo Trade API v2 documentation:
- TOTP Login: `https://mis.kotaksecurities.com/login/1.0/tradeApiLogin`
- MPIN Validation: `https://mis.kotaksecurities.com/login/1.0/tradeApiValidate`
- Portfolio Holdings: `{baseUrl}/portfolio/v1/holdings`
- Live Quotes: `{baseUrl}/script-details/1.0/quotes/neosymbol/{symbols}`
- Account Limits: `{baseUrl}/quick/user/limits`

## License

This project is for educational and personal use only. Please comply with Kotak Securities' API terms of service and rate limits.

## Disclaimer

⚠️ **Investment Risk Warning:**

This tool is for informational purposes only and does not constitute financial advice. Stock market investments carry inherent risks, and past performance does not guarantee future results. Always:

- Do your own research before making investment decisions
- Consult with financial advisors for investment advice
- Never invest more than you can afford to lose
- Understand that automated alerts are based on technical indicators only

The developers of this tool are not responsible for any financial losses incurred from using this application.