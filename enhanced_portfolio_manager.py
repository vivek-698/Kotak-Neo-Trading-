#!/usr/bin/env python3
"""
Enhanced Kotak Portfolio Manager with Advanced Analytics
Integrates technical analysis, risk management, and smart alerts
"""

from kotak_portfolio_manager import KotakPortfolioManager, StockData
from advanced_analytics import TechnicalAnalyzer, RiskManager, MarketIntelligence, SmartAlerts
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List
import numpy as np
import time

class EnhancedPortfolioManager(KotakPortfolioManager):
    """Enhanced Portfolio Manager with Advanced Features"""

    def __init__(self, config_file: str = "config.json"):
        super().__init__(config_file)
        self.technical_analyzer = TechnicalAnalyzer()
        self.risk_manager = RiskManager()
        self.market_intelligence = MarketIntelligence()
        self.smart_alerts = SmartAlerts()
        self.historical_data = {}  # Cache for price history

    def get_historical_prices(self, symbol: str, days: int = 50) -> List[float]:
        """Get historical prices for technical analysis (mock data for now)"""
        # In practice, this would fetch real historical data from API
        # For now, generating realistic mock data

        if symbol in self.historical_data:
            return self.historical_data[symbol]

        # Find current price from portfolio
        current_price = 100  # Default
        for stock in self.portfolio_data:
            if stock.symbol == symbol:
                current_price = stock.current_price
                break

        # Generate realistic price history
        prices = []
        base_price = current_price * 0.9  # Start 10% lower

        for i in range(days):
            # Random walk with slight upward bias
            change = np.random.normal(0.002, 0.02)  # 0.2% daily return, 2% volatility
            base_price *= (1 + change)
            prices.append(base_price)

        # Ensure last price is close to current
        prices[-1] = current_price

        self.historical_data[symbol] = prices
        return prices

    def analyze_stock_with_technicals(self, stock: StockData) -> Dict:
        """Enhanced stock analysis with technical indicators"""

        # Get basic analysis
        basic_analysis = self.analyze_stock_performance(stock)

        # Get historical data for technical analysis
        historical_prices = self.get_historical_prices(stock.symbol)

        # Generate technical signal
        technical_signal = self.technical_analyzer.generate_technical_signal(historical_prices)

        # Check for breakout/breakdown alerts
        breakout_alerts = self.smart_alerts.check_breakout_alerts(historical_prices)

        # Enhanced analysis combining fundamental and technical
        enhanced_analysis = {
            **basic_analysis,
            'technical_signal': technical_signal.signal_type,
            'technical_strength': technical_signal.strength,
            'technical_reasoning': technical_signal.reasoning,
            'indicators': technical_signal.indicators,
            'breakout_alerts': breakout_alerts,
            'combined_recommendation': self._get_combined_recommendation(basic_analysis, technical_signal)
        }

        return enhanced_analysis

    def _get_combined_recommendation(self, fundamental_analysis: Dict, technical_signal) -> str:
        """Combine fundamental and technical analysis for final recommendation"""

        fundamental_action = fundamental_analysis['action']
        technical_action = technical_signal.signal_type
        technical_strength = technical_signal.strength

        # Strong technical signals override fundamental
        if technical_strength > 75 and technical_action == 'BUY':
            return 'STRONG_BUY'
        elif technical_strength > 75 and technical_action == 'SELL':
            return 'STRONG_SELL'

        # Consensus signals
        if fundamental_action == 'CONSIDER_SELL' and technical_action == 'SELL':
            return 'STRONG_SELL'
        elif fundamental_action == 'CONSIDER_SELL' and technical_action == 'BUY':
            return 'CONFLICTED_REVIEW'
        elif fundamental_action == 'HOLD' and technical_action == 'BUY':
            return 'TECHNICAL_BUY'
        elif fundamental_action == 'HOLD' and technical_action == 'SELL':
            return 'TECHNICAL_SELL'

        return fundamental_action

    def generate_portfolio_risk_report(self) -> Dict:
        """Generate comprehensive portfolio risk analysis"""

        if not self.portfolio_data:
            return {}

        # Calculate risk metrics
        risk_metrics = self.risk_manager.calculate_portfolio_risk(self.portfolio_data, {})

        # Get account limits for position sizing
        limits = self.get_limits()
        available_cash = float(limits.get('Net', 0)) if limits else 0

        # Portfolio composition analysis
        total_value = sum(stock.market_value for stock in self.portfolio_data)

        sector_allocation = {}
        for stock in self.portfolio_data:
            # Simplified sector classification (you can enhance this)
            sector = self._classify_sector(stock.symbol)
            weight = (stock.market_value / total_value) * 100
            sector_allocation[sector] = sector_allocation.get(sector, 0) + weight

        # Position sizing suggestions
        position_suggestions = []
        for stock in self.portfolio_data:
            if available_cash > 0:
                suggested_qty = self.risk_manager.suggest_position_size(
                    account_value=total_value + available_cash,
                    stock_price=stock.current_price,
                    risk_per_trade=0.02  # 2% risk per position
                )

                current_qty = stock.quantity
                suggestion = {
                    'symbol': stock.symbol,
                    'current_quantity': current_qty,
                    'suggested_quantity': suggested_qty,
                    'action': 'ADD' if suggested_qty > current_qty else 'REDUCE' if suggested_qty < current_qty else 'HOLD'
                }
                position_suggestions.append(suggestion)

        return {
            'risk_metrics': risk_metrics,
            'sector_allocation': sector_allocation,
            'position_suggestions': position_suggestions,
            'portfolio_value': total_value,
            'available_cash': available_cash,
            'risk_score': self._calculate_overall_risk_score(risk_metrics, sector_allocation)
        }

    def _classify_sector(self, symbol: str) -> str:
        """Classify stock into sector (simplified)"""
        # Simplified sector classification - enhance with real data
        it_stocks = ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM']
        banking_stocks = ['HDFCBANK', 'ICICIBANK', 'SBIN', 'KOTAKBANK', 'AXISBANK']
        pharma_stocks = ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'LUPIN']

        if any(it_stock in symbol for it_stock in it_stocks):
            return 'IT'
        elif any(bank in symbol for bank in banking_stocks):
            return 'Banking'
        elif any(pharma in symbol for pharma in pharma_stocks):
            return 'Pharma'
        else:
            return 'Others'

    def _calculate_overall_risk_score(self, risk_metrics, sector_allocation: Dict) -> str:
        """Calculate overall portfolio risk score"""

        # Concentration risk
        max_sector_weight = max(sector_allocation.values()) if sector_allocation else 0

        # Risk factors scoring
        risk_score = 0

        # Beta risk
        if risk_metrics.portfolio_beta > 1.5:
            risk_score += 30
        elif risk_metrics.portfolio_beta > 1.2:
            risk_score += 20
        elif risk_metrics.portfolio_beta < 0.8:
            risk_score += 10

        # Concentration risk
        if max_sector_weight > 60:
            risk_score += 25
        elif max_sector_weight > 40:
            risk_score += 15

        # VaR risk
        if risk_metrics.concentration_risk > 30:
            risk_score += 20
        elif risk_metrics.concentration_risk > 20:
            risk_score += 10

        # Determine risk level
        if risk_score >= 50:
            return 'HIGH_RISK'
        elif risk_score >= 25:
            return 'MEDIUM_RISK'
        else:
            return 'LOW_RISK'

    def get_market_outlook(self) -> Dict:
        """Get comprehensive market outlook and sentiment"""

        # Get sector performance
        sector_performance = self.market_intelligence.get_sector_performance()

        # Mock Nifty data for market regime analysis
        nifty_prices = [15000 + i * 50 + np.random.normal(0, 100) for i in range(50)]
        market_regime = self.market_intelligence.analyze_market_regime(nifty_prices)

        # Get volatility index
        vix = self.market_intelligence.get_volatility_index()

        # Market sentiment based on various factors
        market_sentiment = self._determine_market_sentiment(sector_performance, market_regime, vix)

        return {
            'market_regime': market_regime,
            'volatility_index': vix,
            'sector_performance': sector_performance,
            'market_sentiment': market_sentiment,
            'trading_recommendation': self._get_market_trading_recommendation(market_regime, vix)
        }

    def _determine_market_sentiment(self, sector_performance: Dict, regime: str, vix: float) -> str:
        """Determine overall market sentiment"""

        positive_sectors = sum(1 for perf in sector_performance.values() if perf > 0)
        total_sectors = len(sector_performance)

        if regime == 'BULL_MARKET' and vix < 20 and positive_sectors >= total_sectors * 0.7:
            return 'VERY_BULLISH'
        elif regime == 'BULL_MARKET' and positive_sectors >= total_sectors * 0.5:
            return 'BULLISH'
        elif regime == 'BEAR_MARKET' or vix > 30:
            return 'BEARISH'
        elif positive_sectors < total_sectors * 0.3:
            return 'VERY_BEARISH'
        else:
            return 'NEUTRAL'

    def _get_market_trading_recommendation(self, regime: str, vix: float) -> str:
        """Get trading recommendation based on market conditions"""

        if regime == 'BULL_MARKET' and vix < 20:
            return 'AGGRESSIVE_BUYING'
        elif regime == 'BULL_MARKET':
            return 'SELECTIVE_BUYING'
        elif regime == 'BEAR_MARKET' and vix > 25:
            return 'DEFENSIVE_CASH'
        elif regime == 'BEAR_MARKET':
            return 'CAUTIOUS_SELLING'
        else:
            return 'RANGE_TRADING'

    def generate_enhanced_report(self) -> str:
        """Generate comprehensive enhanced portfolio report"""

        if not self.portfolio_data:
            return "No portfolio data available"

        report = []
        report.append("=" * 90)
        report.append("🚀 ENHANCED KOTAK NEO PORTFOLIO ANALYSIS")
        report.append("=" * 90)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Portfolio Summary
        total_investment = sum(stock.holding_cost for stock in self.portfolio_data)
        total_current_value = sum(stock.market_value for stock in self.portfolio_data)
        total_pnl = total_current_value - total_investment
        total_pnl_percent = (total_pnl / total_investment) * 100 if total_investment > 0 else 0

        report.append("📊 PORTFOLIO OVERVIEW:")
        report.append("-" * 50)
        report.append(f"Total Investment: ₹{total_investment:,.2f}")
        report.append(f"Current Value: ₹{total_current_value:,.2f}")
        report.append(f"Total P&L: ₹{total_pnl:,.2f} ({total_pnl_percent:+.2f}%)")
        report.append("")

        # Market Outlook
        market_outlook = self.get_market_outlook()
        report.append("🌍 MARKET OUTLOOK:")
        report.append("-" * 50)
        report.append(f"Market Regime: {market_outlook['market_regime']}")
        report.append(f"Market Sentiment: {market_outlook['market_sentiment']}")
        report.append(f"Volatility (VIX): {market_outlook['volatility_index']:.1f}")
        report.append(f"Trading Recommendation: {market_outlook['trading_recommendation']}")
        report.append("")

        # Portfolio Risk Analysis
        risk_report = self.generate_portfolio_risk_report()
        if risk_report:
            report.append("⚠️ RISK ANALYSIS:")
            report.append("-" * 50)
            report.append(f"Overall Risk Level: {risk_report['risk_score']}")
            report.append(f"Portfolio Beta: {risk_report['risk_metrics'].portfolio_beta:.2f}")
            report.append(f"Concentration Risk: {risk_report['risk_metrics'].concentration_risk:.1f}%")
            report.append(f"Daily VaR (95%): ₹{risk_report['risk_metrics'].portfolio_var:,.2f}")

            report.append("\nSector Allocation:")
            for sector, weight in risk_report['sector_allocation'].items():
                report.append(f"  {sector}: {weight:.1f}%")
            report.append("")

        # Enhanced Stock Analysis
        report.append("📈 ENHANCED STOCK ANALYSIS:")
        report.append("-" * 50)

        for stock in self.portfolio_data:
            enhanced_analysis = self.analyze_stock_with_technicals(stock)

            report.append(f"\n🏷️ {stock.symbol} ({stock.display_symbol})")
            report.append(f"   Quantity: {stock.quantity} | Avg Price: ₹{stock.avg_price:.2f}")
            report.append(f"   Current Price: ₹{stock.current_price:.2f} | Market Value: ₹{stock.market_value:,.2f}")
            report.append(f"   P&L: ₹{stock.pnl:.2f} ({stock.pnl_percent:+.2f}%)")

            # Technical Analysis
            report.append(f"   📊 Technical Signal: {enhanced_analysis['technical_signal']} ({enhanced_analysis['technical_strength']:.0f}%)")
            report.append(f"   📋 RSI: {enhanced_analysis['indicators'].get('rsi', 0):.1f}")

            # Final Recommendation
            recommendation = enhanced_analysis['combined_recommendation']
            action_emoji = {
                'STRONG_BUY': '🟢',
                'TECHNICAL_BUY': '🟢',
                'CONSIDER_SELL': '🟡',
                'STRONG_SELL': '🔴',
                'TECHNICAL_SELL': '🔴',
                'CONFLICTED_REVIEW': '🟠',
                'HOLD': '⚪'
            }

            report.append(f"   {action_emoji.get(recommendation, '⚪')} Final Recommendation: {recommendation}")
            report.append(f"   💡 Reasoning: {enhanced_analysis['technical_reasoning']}")

            # Breakout alerts
            if enhanced_analysis['breakout_alerts']:
                for alert in enhanced_analysis['breakout_alerts']:
                    report.append(f"   🚨 Alert: {alert['message']}")

        # Position Sizing Suggestions
        if risk_report and risk_report['position_suggestions']:
            report.append("\n💰 POSITION SIZING SUGGESTIONS:")
            report.append("-" * 50)
            for suggestion in risk_report['position_suggestions']:
                if suggestion['action'] != 'HOLD':
                    report.append(f"{suggestion['symbol']}: {suggestion['action']} to {suggestion['suggested_quantity']} shares")

        return "\n".join(report)

    def run_enhanced_monitoring_loop(self, interval_minutes: int = 15):
        """Enhanced monitoring with technical analysis and alerts"""

        self.logger.info(f"Starting enhanced portfolio monitoring (every {interval_minutes} minutes)")

        while True:
            try:
                # Update portfolio and prices
                if self.portfolio_data:
                    self.update_live_prices()
                else:
                    self.get_portfolio()

                if self.portfolio_data:
                    # Generate enhanced analysis
                    enhanced_alerts = []

                    for stock in self.portfolio_data:
                        analysis = self.analyze_stock_with_technicals(stock)

                        # Check for strong signals
                        if analysis['technical_strength'] > 80:
                            enhanced_alerts.append({
                                'type': 'STRONG_TECHNICAL_SIGNAL',
                                'symbol': stock.symbol,
                                'signal': analysis['technical_signal'],
                                'strength': analysis['technical_strength'],
                                'message': f"{stock.symbol}: {analysis['technical_signal']} signal ({analysis['technical_strength']:.0f}%)"
                            })

                        # Add breakout alerts
                        enhanced_alerts.extend(analysis['breakout_alerts'])

                    # Send enhanced notifications
                    for alert in enhanced_alerts:
                        subject = f"Enhanced Alert: {alert.get('symbol', 'Market')} - {alert.get('type', 'Alert')}"
                        message = alert.get('message', '') + f"\n\nAction: {alert.get('action', 'Monitor')}"
                        self.send_notification(subject, message)
                        self.logger.info(f"Enhanced Alert: {alert.get('message', '')}")

                    # Print enhanced summary
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Enhanced Portfolio Status:")

                    # Market outlook
                    market_outlook = self.get_market_outlook()
                    print(f"🌍 Market: {market_outlook['market_sentiment']} | VIX: {market_outlook['volatility_index']:.1f}")

                    # Portfolio risk
                    risk_report = self.generate_portfolio_risk_report()
                    if risk_report:
                        print(f"⚠️ Risk Level: {risk_report['risk_score']} | Beta: {risk_report['risk_metrics'].portfolio_beta:.2f}")

                    # Stock analysis
                    for stock in self.portfolio_data:
                        analysis = self.analyze_stock_with_technicals(stock)
                        status = "📈" if stock.pnl_percent > 0 else "📉" if stock.pnl_percent < 0 else "➡️"
                        technical_signal = "🟢" if analysis['technical_signal'] == 'BUY' else "🔴" if analysis['technical_signal'] == 'SELL' else "⚪"

                        print(f"  {status} {stock.symbol}: ₹{stock.current_price:.2f} ({stock.pnl_percent:+.2f}%) "
                              f"{technical_signal} {analysis['combined_recommendation']} | RSI: {analysis['indicators'].get('rsi', 0):.0f}")

                    # Show account summary
                    limits = self.get_limits()
                    if limits:
                        available_cash = float(limits.get('Net', 0))
                        margin_used = float(limits.get('MarginUsed', 0))
                        print(f"\n💰 Available: ₹{available_cash:,.2f} | Margin: ₹{margin_used:,.2f}")

                # Wait for next iteration
                time.sleep(interval_minutes * 60)

            except KeyboardInterrupt:
                self.logger.info("Enhanced monitoring stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in enhanced monitoring loop: {str(e)}")
                time.sleep(60)

def main():
    """Main function for enhanced portfolio manager"""
    manager = EnhancedPortfolioManager()

    print("🚀 Enhanced Kotak Neo Portfolio Manager")
    print("=" * 50)

    # Get TOTP from user
    totp = input("Enter TOTP from your authenticator app: ").strip()

    if not totp or len(totp) != 6:
        print("❌ Invalid TOTP. Please enter a 6-digit TOTP.")
        return

    # Login
    print("🔐 Logging in...")
    if not manager.login(totp):
        print("❌ Failed to login. Please check credentials and TOTP.")
        return

    print("✅ Login successful!")

    # Get portfolio
    print("📊 Analyzing portfolio...")
    portfolio = manager.get_portfolio()
    if not portfolio:
        print("⚠️ No portfolio data found")
        return

    print(f"✅ Portfolio loaded with {len(portfolio)} holdings")

    # Generate enhanced report
    enhanced_report = manager.generate_enhanced_report()
    print("\n" + enhanced_report)

    # Ask for monitoring
    start_monitoring = input("\nStart enhanced monitoring? (y/n): ").lower().strip()

    if start_monitoring == 'y':
        interval = input("Enter monitoring interval in minutes (default 15): ").strip()
        try:
            interval = int(interval) if interval else 15
        except ValueError:
            interval = 15

        print(f"\n🚀 Starting enhanced monitoring every {interval} minutes...")
        print("Features: Technical Analysis, Risk Management, Smart Alerts")
        print("Press Ctrl+C to stop\n")

        manager.run_enhanced_monitoring_loop(interval)
    else:
        print("Enhanced portfolio analysis completed!")

if __name__ == "__main__":
    main()