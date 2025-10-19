#!/usr/bin/env python3
"""
Kotak Neo Portfolio Manager
A comprehensive tool for portfolio management using Kotak Neo API v2
Features: TOTP Login, Portfolio tracking, Stock performance analysis, Buy/Sell notifications
"""

import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import requests
from dataclasses import dataclass
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import urllib.parse

@dataclass
class StockData:
    symbol: str
    display_symbol: str
    quantity: int
    avg_price: float
    current_price: float
    ltp: float
    pnl: float
    pnl_percent: float
    market_value: float
    exchange_segment: str
    instrument_token: str
    sellable_quantity: int
    holding_cost: float
    unrealized_gain_loss: float

@dataclass
class PriceAlert:
    symbol: str
    highest_price: float
    lowest_price: float
    current_price: float
    alert_threshold_high: float
    alert_threshold_low: float

class KotakPortfolioManager:
    def __init__(self, config_file: str = "config.json"):
        self.config = self.load_config(config_file)
        self.access_token = self.config['credentials']['access_token']
        self.session_token = None
        self.session_sid = None
        self.base_url = None
        self.portfolio_data = []
        self.price_alerts = {}
        self.setup_logging()

        # Fixed login endpoints
        self.totp_login_url = "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin"
        self.mpin_validate_url = "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate"

    def load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            default_config = {
                "credentials": {
                    "access_token": "YOUR_ACCESS_TOKEN",
                    "mobile_number": "YOUR_MOBILE_NUMBER",
                    "ucc": "YOUR_CLIENT_CODE",
                    "mpin": "YOUR_MPIN"
                },
                "notification": {
                    "email_enabled": True,
                    "email_smtp": "smtp.gmail.com",
                    "email_port": 587,
                    "email_user": "your_email@gmail.com",
                    "email_password": "your_app_password",
                    "notification_email": "your_notification_email@gmail.com"
                },
                "trading": {
                    "profit_threshold": 10.0,
                    "loss_threshold": -5.0,
                    "price_change_threshold": 5.0
                }
            }

            print("\n⚠️  Configuration Setup Required:")
            print("Please update config.json with your actual credentials:")
            print("1. access_token: Get this from NEO App → Invest → Trade API → API Dashboard")
            print("2. mobile_number: Your registered mobile number (with +91)")
            print("3. ucc: Your Unique Client Code (Client ID)")
            print("4. mpin: Your 6-digit MPIN")
            print("5. Setup email notifications if needed")
            print("\nFor TOTP setup:")
            print("- Go to NEO Dashboard → TOTP Registration")
            print("- Scan QR code with Google/Microsoft Authenticator")

            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=4)

            print(f"Created default config file: {config_file}")
            print("Please update the configuration with your actual credentials.")
            return default_config

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('kotak_portfolio.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def login_with_totp(self, totp: str) -> bool:
        """Step 1: Login with TOTP to get view token and view sid"""
        try:
            headers = {
                "Authorization": self.access_token,
                "neo-fin-key": "neotradeapi",
                "Content-Type": "application/json"
            }

            payload = {
                "mobileNumber": self.config['credentials']['mobile_number'],
                "ucc": self.config['credentials']['ucc'],
                "totp": totp
            }

            response = requests.post(self.totp_login_url, headers=headers, json=payload)

            if response.status_code == 200:
                data = response.json().get('data', {})
                if data.get('status') == 'success':
                    self.view_token = data.get('token')
                    self.view_sid = data.get('sid')
                    self.logger.info("TOTP login successful")
                    return True

            self.logger.error(f"TOTP login failed: {response.text}")
            return False

        except Exception as e:
            self.logger.error(f"TOTP login error: {str(e)}")
            return False

    def validate_mpin(self) -> bool:
        """Step 2: Validate MPIN to get session token and base URL"""
        try:
            headers = {
                "Authorization": self.access_token,
                "neo-fin-key": "neotradeapi",
                "sid": self.view_sid,
                "Auth": self.view_token,
                "Content-Type": "application/json"
            }

            payload = {
                "mpin": self.config['credentials']['mpin']
            }

            response = requests.post(self.mpin_validate_url, headers=headers, json=payload)

            if response.status_code == 200:
                data = response.json().get('data', {})
                if data.get('status') == 'success':
                    self.session_token = data.get('token')
                    self.session_sid = data.get('sid')
                    self.base_url = data.get('baseUrl')
                    self.logger.info("MPIN validation successful")
                    return True

            self.logger.error(f"MPIN validation failed: {response.text}")
            return False

        except Exception as e:
            self.logger.error(f"MPIN validation error: {str(e)}")
            return False

    def login(self, totp: str) -> bool:
        """Complete login process with TOTP"""
        if not self.login_with_totp(totp):
            return False
        return self.validate_mpin()

    def get_portfolio(self) -> List[StockData]:
        """Fetch current portfolio holdings using v1 API"""
        try:
            if not self.session_token or not self.base_url:
                self.logger.error("Not logged in. Please login first.")
                return []

            url = f"{self.base_url}/portfolio/v1/holdings"
            headers = {
                "Auth": self.session_token,
                "Sid": self.session_sid,
                "neo-fin-key": "neotradeapi",
                "accept": "application/json"
            }

            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                self.logger.error(f"Failed to fetch holdings: {response.text}")
                return []

            data = response.json()
            holdings = data.get('data', [])

            portfolio = []
            for holding in holdings:
                # Calculate PnL
                holding_cost = float(holding.get('holdingCost', 0))
                market_value = float(holding.get('mktValue', 0))
                pnl = float(holding.get('unrealisedGainLoss', 0))
                pnl_percent = (pnl / holding_cost * 100) if holding_cost > 0 else 0

                stock_data = StockData(
                    symbol=holding.get('symbol', ''),
                    display_symbol=holding.get('displaySymbol', ''),
                    quantity=int(holding.get('quantity', 0)),
                    avg_price=float(holding.get('averagePrice', 0)),
                    current_price=float(holding.get('closingPrice', 0)),
                    ltp=float(holding.get('closingPrice', 0)),
                    pnl=pnl,
                    pnl_percent=pnl_percent,
                    market_value=market_value,
                    exchange_segment=holding.get('exchangeSegment', ''),
                    instrument_token=str(holding.get('instrumentToken', '')),
                    sellable_quantity=int(holding.get('sellableQuantity', 0)),
                    holding_cost=holding_cost,
                    unrealized_gain_loss=float(holding.get('unrealisedGainLoss', 0))
                )
                portfolio.append(stock_data)

            self.portfolio_data = portfolio
            self.logger.info(f"Fetched portfolio with {len(portfolio)} holdings")
            return portfolio

        except Exception as e:
            self.logger.error(f"Error fetching portfolio: {str(e)}")
            return []

    def get_live_quotes(self, symbols: List[str]) -> Dict[str, Dict]:
        """Get live quotes for multiple symbols"""
        try:
            if not symbols:
                return {}

            # Format symbols for API (exchange_segment|symbol)
            query_symbols = []
            for stock in self.portfolio_data:
                if stock.symbol in symbols:
                    query_symbols.append(f"{stock.exchange_segment}|{stock.instrument_token}")

            if not query_symbols:
                return {}

            query_string = ",".join(query_symbols)
            url = f"{self.base_url}/script-details/1.0/quotes/neosymbol/{query_string}/ltp"

            headers = {
                "Authorization": self.access_token,
                "Content-Type": "application/json"
            }

            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                self.logger.error(f"Failed to fetch quotes: {response.text}")
                return {}

            quotes_data = response.json()
            result = {}

            for quote in quotes_data:
                symbol = quote.get('display_symbol', '')
                result[symbol] = {
                    'ltp': float(quote.get('ltp', 0)),
                    'change': float(quote.get('change', 0)),
                    'per_change': float(quote.get('per_change', 0)),
                    'volume': int(quote.get('last_volume', 0))
                }

            return result

        except Exception as e:
            self.logger.error(f"Error fetching quotes: {str(e)}")
            return {}

    def get_positions(self) -> List[Dict]:
        """Get current day positions"""
        try:
            if not self.session_token or not self.base_url:
                self.logger.error("Not logged in. Please login first.")
                return []

            url = f"{self.base_url}/quick/user/positions"
            headers = {
                "Auth": self.session_token,
                "Sid": self.session_sid,
                "neo-fin-key": "neotradeapi",
                "accept": "application/json"
            }

            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                self.logger.error(f"Failed to fetch positions: {response.text}")
                return []

            data = response.json()
            return data.get('data', [])

        except Exception as e:
            self.logger.error(f"Error fetching positions: {str(e)}")
            return []

    def get_limits(self) -> Dict:
        """Get account limits and margins"""
        try:
            if not self.session_token or not self.base_url:
                self.logger.error("Not logged in. Please login first.")
                return {}

            url = f"{self.base_url}/quick/user/limits"
            headers = {
                "Auth": self.session_token,
                "Sid": self.session_sid,
                "neo-fin-key": "neotradeapi",
                "accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded"
            }

            # Request all segments and products
            jdata = json.dumps({"seg": "ALL", "exch": "ALL", "prod": "ALL"})
            data = f"jData={urllib.parse.quote(jdata)}"

            response = requests.post(url, headers=headers, data=data)

            if response.status_code != 200:
                self.logger.error(f"Failed to fetch limits: {response.text}")
                return {}

            return response.json()

        except Exception as e:
            self.logger.error(f"Error fetching limits: {str(e)}")
            return {}

    def analyze_stock_performance(self, stock: StockData) -> Dict[str, str]:
        """Analyze individual stock performance and provide recommendations"""
        profit_threshold = self.config['trading']['profit_threshold']
        loss_threshold = self.config['trading']['loss_threshold']

        analysis = {
            'symbol': stock.symbol,
            'action': 'HOLD',
            'reason': '',
            'pnl_percent': stock.pnl_percent,
            'current_price': stock.current_price,
            'avg_price': stock.avg_price
        }

        if stock.pnl_percent >= profit_threshold:
            analysis['action'] = 'CONSIDER_SELL'
            analysis['reason'] = f'Profit of {stock.pnl_percent:.2f}% exceeds threshold of {profit_threshold}%'
        elif stock.pnl_percent <= loss_threshold:
            analysis['action'] = 'REVIEW_SELL'
            analysis['reason'] = f'Loss of {stock.pnl_percent:.2f}% exceeds threshold of {loss_threshold}%'
        else:
            analysis['reason'] = f'PnL of {stock.pnl_percent:.2f}% within normal range'

        return analysis

    def update_live_prices(self):
        """Update current prices for all portfolio stocks"""
        try:
            if not self.portfolio_data:
                return

            symbols = [stock.symbol for stock in self.portfolio_data]
            quotes = self.get_live_quotes(symbols)

            for stock in self.portfolio_data:
                if stock.display_symbol in quotes:
                    quote_data = quotes[stock.display_symbol]
                    stock.current_price = quote_data['ltp']
                    stock.ltp = quote_data['ltp']

                    # Recalculate PnL with new price
                    new_market_value = stock.current_price * stock.quantity
                    stock.market_value = new_market_value
                    stock.pnl = new_market_value - stock.holding_cost
                    stock.pnl_percent = (stock.pnl / stock.holding_cost * 100) if stock.holding_cost > 0 else 0

            self.logger.info("Updated live prices for portfolio")

        except Exception as e:
            self.logger.error(f"Error updating live prices: {str(e)}")

    def track_price_extremes(self, symbol: str, current_price: float):
        """Track highest and lowest prices for buy/sell alerts"""
        if symbol not in self.price_alerts:
            self.price_alerts[symbol] = PriceAlert(
                symbol=symbol,
                highest_price=current_price,
                lowest_price=current_price,
                current_price=current_price,
                alert_threshold_high=current_price * 1.05,  # 5% above current
                alert_threshold_low=current_price * 0.95    # 5% below current
            )
        else:
            alert = self.price_alerts[symbol]
            alert.current_price = current_price

            # Update highest price
            if current_price > alert.highest_price:
                alert.highest_price = current_price
                alert.alert_threshold_low = current_price * 0.95  # Update sell threshold

            # Update lowest price
            if current_price < alert.lowest_price:
                alert.lowest_price = current_price
                alert.alert_threshold_high = current_price * 1.05  # Update buy threshold

    def check_price_alerts(self) -> List[Dict]:
        """Check for price alert conditions"""
        alerts = []

        for symbol, alert in self.price_alerts.items():
            current_price = alert.current_price

            # Check if price reached new high (sell signal)
            if current_price >= alert.alert_threshold_high:
                alerts.append({
                    'type': 'SELL_ALERT',
                    'symbol': symbol,
                    'message': f'{symbol} reached high of ₹{current_price:.2f} (was ₹{alert.highest_price:.2f})',
                    'price': current_price,
                    'action': 'Consider selling - price at high'
                })

            # Check if price reached new low (buy signal)
            if current_price <= alert.alert_threshold_low:
                alerts.append({
                    'type': 'BUY_ALERT',
                    'symbol': symbol,
                    'message': f'{symbol} dropped to ₹{current_price:.2f} (was ₹{alert.lowest_price:.2f})',
                    'price': current_price,
                    'action': 'Consider buying - price at low'
                })

        return alerts

    def send_notification(self, subject: str, message: str):
        """Send email notification"""
        if not self.config['notification']['email_enabled']:
            return

        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['notification']['email_user']
            msg['To'] = self.config['notification']['notification_email']
            msg['Subject'] = subject

            msg.attach(MIMEText(message, 'plain'))

            server = smtplib.SMTP(
                self.config['notification']['email_smtp'],
                self.config['notification']['email_port']
            )
            server.starttls()
            server.login(
                self.config['notification']['email_user'],
                self.config['notification']['email_password']
            )

            server.send_message(msg)
            server.quit()

            self.logger.info(f"Notification sent: {subject}")

        except Exception as e:
            self.logger.error(f"Failed to send notification: {str(e)}")

    def generate_portfolio_report(self) -> str:
        """Generate comprehensive portfolio report"""
        if not self.portfolio_data:
            return "No portfolio data available"

        report = []
        report.append("=" * 80)
        report.append("KOTAK NEO PORTFOLIO REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        total_investment = sum(stock.avg_price * stock.quantity for stock in self.portfolio_data)
        total_current_value = sum(stock.market_value for stock in self.portfolio_data)
        total_pnl = total_current_value - total_investment
        total_pnl_percent = (total_pnl / total_investment) * 100 if total_investment > 0 else 0

        report.append("PORTFOLIO SUMMARY:")
        report.append("-" * 40)
        report.append(f"Total Investment: ₹{total_investment:,.2f}")
        report.append(f"Current Value: ₹{total_current_value:,.2f}")
        report.append(f"Total P&L: ₹{total_pnl:,.2f} ({total_pnl_percent:+.2f}%)")
        report.append("")

        report.append("INDIVIDUAL STOCK ANALYSIS:")
        report.append("-" * 40)

        for stock in self.portfolio_data:
            analysis = self.analyze_stock_performance(stock)
            report.append(f"Symbol: {stock.symbol}")
            report.append(f"  Quantity: {stock.quantity}")
            report.append(f"  Avg Price: ₹{stock.avg_price:.2f}")
            report.append(f"  Current Price: ₹{stock.current_price:.2f}")
            report.append(f"  P&L: ₹{stock.pnl:.2f} ({stock.pnl_percent:+.2f}%)")
            report.append(f"  Action: {analysis['action']}")
            report.append(f"  Reason: {analysis['reason']}")
            report.append("")

        return "\n".join(report)

    def run_monitoring_loop(self, interval_minutes: int = 15):
        """Main monitoring loop"""
        self.logger.info(f"Starting portfolio monitoring (checking every {interval_minutes} minutes)")

        while True:
            try:
                # Update live prices for existing portfolio
                if self.portfolio_data:
                    self.update_live_prices()
                else:
                    # Fetch fresh portfolio data
                    self.get_portfolio()

                if self.portfolio_data:
                    # Update price tracking for alerts
                    for stock in self.portfolio_data:
                        self.track_price_extremes(stock.symbol, stock.current_price)

                    # Check for price alerts
                    alerts = self.check_price_alerts()

                    # Send notifications for alerts
                    for alert in alerts:
                        subject = f"Stock Alert: {alert['symbol']} - {alert['type']}"
                        message = f"{alert['message']}\n\nAction: {alert['action']}"
                        self.send_notification(subject, message)
                        self.logger.info(f"Alert: {alert['message']}")

                    # Generate and log portfolio report
                    report = self.generate_portfolio_report()
                    self.logger.info(f"Portfolio updated. Total holdings: {len(self.portfolio_data)}")

                    # Print summary to console
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Portfolio Status:")
                    for stock in self.portfolio_data:
                        analysis = self.analyze_stock_performance(stock)
                        status = "📈" if stock.pnl_percent > 0 else "📉" if stock.pnl_percent < 0 else "➡️"
                        print(f"  {status} {stock.symbol}: ₹{stock.current_price:.2f} ({stock.pnl_percent:+.2f}%) - {analysis['action']}")

                    # Show account limits
                    limits = self.get_limits()
                    if limits:
                        available_cash = float(limits.get('Net', 0))
                        margin_used = float(limits.get('MarginUsed', 0))
                        print(f"\n💰 Available Cash: ₹{available_cash:,.2f} | Margin Used: ₹{margin_used:,.2f}")

                # Wait for next iteration
                time.sleep(interval_minutes * 60)

            except KeyboardInterrupt:
                self.logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
                time.sleep(60)  # Wait 1 minute before retrying

def main():
    """Main function to run the portfolio manager"""
    manager = KotakPortfolioManager()

    print("Kotak Neo Portfolio Manager v2")
    print("=" * 40)

    # Get TOTP from user
    totp = input("Enter TOTP from your authenticator app: ").strip()

    if not totp or len(totp) != 6:
        print("❌ Invalid TOTP. Please enter a 6-digit TOTP.")
        return

    # Login with TOTP
    print("🔐 Logging in...")
    if not manager.login(totp):
        print("❌ Failed to login. Please check your credentials and TOTP.")
        return

    print("✅ Login successful!")

    # Get initial portfolio
    print("📊 Fetching portfolio...")
    portfolio = manager.get_portfolio()
    if not portfolio:
        print("⚠️  No portfolio data found or failed to fetch portfolio")
        return

    print(f"✅ Portfolio loaded with {len(portfolio)} holdings")

    # Generate initial report
    report = manager.generate_portfolio_report()
    print("\n" + report)

    # Show account limits
    limits = manager.get_limits()
    if limits:
        available_cash = float(limits.get('Net', 0))
        margin_used = float(limits.get('MarginUsed', 0))
        collateral_value = float(limits.get('CollateralValue', 0))
        print(f"\n💰 Account Summary:")
        print(f"   Available Cash: ₹{available_cash:,.2f}")
        print(f"   Margin Used: ₹{margin_used:,.2f}")
        print(f"   Collateral Value: ₹{collateral_value:,.2f}")

    # Ask user if they want to start monitoring
    start_monitoring = input("\nStart continuous monitoring? (y/n): ").lower().strip()

    if start_monitoring == 'y':
        interval = input("Enter monitoring interval in minutes (default 15): ").strip()
        try:
            interval = int(interval) if interval else 15
        except ValueError:
            interval = 15

        print(f"\n🚀 Starting monitoring every {interval} minutes...")
        print("Press Ctrl+C to stop monitoring\n")

        manager.run_monitoring_loop(interval)
    else:
        print("Portfolio report generated. Run again to start monitoring.")

if __name__ == "__main__":
    main()