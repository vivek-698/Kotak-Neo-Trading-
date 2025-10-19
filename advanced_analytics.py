#!/usr/bin/env python3
"""
Advanced Analytics Module for Kotak Portfolio Manager
Provides technical analysis, risk management, and market intelligence
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import requests
import json
import logging
from dataclasses import dataclass

@dataclass
class TechnicalSignal:
    signal_type: str  # 'BUY', 'SELL', 'HOLD'
    strength: float   # 0-100
    indicators: Dict[str, float]
    reasoning: str

@dataclass
class RiskMetrics:
    portfolio_var: float
    portfolio_beta: float
    sharpe_ratio: float
    max_drawdown: float
    concentration_risk: float

class TechnicalAnalyzer:
    """Technical Analysis Engine"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """Calculate Relative Strength Index"""
        if len(prices) < period + 1:
            return 50.0

        prices = np.array(prices)
        deltas = np.diff(prices)

        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])

        if avg_loss == 0:
            return 100.0

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_macd(self, prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[float, float, float]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if len(prices) < slow:
            return 0.0, 0.0, 0.0

        prices = np.array(prices)

        # Calculate EMAs
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)

        macd_line = ema_fast - ema_slow
        signal_line = self.calculate_ema([macd_line], signal)
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    def calculate_ema(self, prices: np.ndarray, period: int) -> float:
        """Calculate Exponential Moving Average"""
        if len(prices) == 0:
            return 0.0

        multiplier = 2 / (period + 1)
        ema = prices[0]

        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))

        return ema

    def calculate_sma(self, prices: List[float], period: int) -> float:
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return np.mean(prices) if prices else 0.0
        return np.mean(prices[-period:])

    def calculate_bollinger_bands(self, prices: List[float], period: int = 20, std_dev: float = 2) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        if len(prices) < period:
            mean_price = np.mean(prices) if prices else 0.0
            return mean_price, mean_price, mean_price

        sma = self.calculate_sma(prices, period)
        std = np.std(prices[-period:])

        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)

        return upper_band, sma, lower_band

    def detect_support_resistance(self, prices: List[float], window: int = 10) -> Tuple[List[float], List[float]]:
        """Detect support and resistance levels"""
        if len(prices) < window * 2:
            return [], []

        prices = np.array(prices)
        support_levels = []
        resistance_levels = []

        for i in range(window, len(prices) - window):
            # Local minimum (support)
            if prices[i] == min(prices[i-window:i+window+1]):
                support_levels.append(prices[i])

            # Local maximum (resistance)
            if prices[i] == max(prices[i-window:i+window+1]):
                resistance_levels.append(prices[i])

        return support_levels, resistance_levels

    def generate_technical_signal(self, prices: List[float], volumes: List[float] = None) -> TechnicalSignal:
        """Generate comprehensive technical analysis signal"""
        if len(prices) < 20:
            return TechnicalSignal("HOLD", 50.0, {}, "Insufficient data for analysis")

        current_price = prices[-1]

        # Calculate indicators
        rsi = self.calculate_rsi(prices)
        macd_line, signal_line, histogram = self.calculate_macd(prices)
        sma_20 = self.calculate_sma(prices, 20)
        sma_50 = self.calculate_sma(prices, 50)
        upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands(prices)

        indicators = {
            'rsi': rsi,
            'macd': macd_line,
            'macd_signal': signal_line,
            'sma_20': sma_20,
            'sma_50': sma_50,
            'bb_upper': upper_bb,
            'bb_lower': lower_bb,
            'price': current_price
        }

        # Generate signals
        signals = []
        reasoning_parts = []

        # RSI signals
        if rsi < 30:
            signals.append(70)  # Strong buy
            reasoning_parts.append(f"RSI oversold ({rsi:.1f})")
        elif rsi > 70:
            signals.append(30)  # Strong sell
            reasoning_parts.append(f"RSI overbought ({rsi:.1f})")
        else:
            signals.append(50)
            reasoning_parts.append(f"RSI neutral ({rsi:.1f})")

        # MACD signals
        if macd_line > signal_line and histogram > 0:
            signals.append(65)
            reasoning_parts.append("MACD bullish crossover")
        elif macd_line < signal_line and histogram < 0:
            signals.append(35)
            reasoning_parts.append("MACD bearish crossover")
        else:
            signals.append(50)

        # Moving Average signals
        if current_price > sma_20 > sma_50:
            signals.append(70)
            reasoning_parts.append("Price above moving averages")
        elif current_price < sma_20 < sma_50:
            signals.append(30)
            reasoning_parts.append("Price below moving averages")
        else:
            signals.append(50)

        # Bollinger Bands signals
        if current_price < lower_bb:
            signals.append(75)
            reasoning_parts.append("Price below lower Bollinger Band")
        elif current_price > upper_bb:
            signals.append(25)
            reasoning_parts.append("Price above upper Bollinger Band")
        else:
            signals.append(50)

        # Calculate final signal strength
        avg_signal = np.mean(signals)

        # Determine signal type
        if avg_signal >= 65:
            signal_type = "BUY"
        elif avg_signal <= 35:
            signal_type = "SELL"
        else:
            signal_type = "HOLD"

        reasoning = "; ".join(reasoning_parts)

        return TechnicalSignal(signal_type, avg_signal, indicators, reasoning)

class RiskManager:
    """Portfolio Risk Management"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def calculate_portfolio_risk(self, holdings: List, market_data: Dict) -> RiskMetrics:
        """Calculate comprehensive portfolio risk metrics"""

        # Portfolio value
        total_value = sum(holding.market_value for holding in holdings)
        weights = [holding.market_value / total_value for holding in holdings]

        # Calculate portfolio beta (simplified)
        portfolio_beta = self.calculate_portfolio_beta(holdings, weights)

        # Calculate concentration risk
        concentration_risk = self.calculate_concentration_risk(weights)

        # Calculate Value at Risk (simplified)
        portfolio_var = self.calculate_var(holdings, weights)

        # Calculate Sharpe ratio (simplified)
        sharpe_ratio = self.calculate_sharpe_ratio(holdings)

        # Calculate max drawdown
        max_drawdown = self.calculate_max_drawdown(holdings)

        return RiskMetrics(
            portfolio_var=portfolio_var,
            portfolio_beta=portfolio_beta,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            concentration_risk=concentration_risk
        )

    def calculate_portfolio_beta(self, holdings: List, weights: List[float]) -> float:
        """Calculate portfolio beta (simplified assumption of individual betas)"""
        # Simplified: assume average beta of 1.0 for individual stocks
        # In practice, you'd fetch actual beta values from market data
        sector_betas = {
            'IT': 1.2,
            'Banking': 1.1,
            'Pharma': 0.9,
            'FMCG': 0.8,
            'Auto': 1.3,
            'Energy': 1.4
        }

        portfolio_beta = 0.0
        for i, holding in enumerate(holdings):
            # Estimate sector beta (simplified)
            beta = 1.0  # Default beta
            portfolio_beta += weights[i] * beta

        return portfolio_beta

    def calculate_concentration_risk(self, weights: List[float]) -> float:
        """Calculate concentration risk using Herfindahl index"""
        return sum(w**2 for w in weights) * 100

    def calculate_var(self, holdings: List, weights: List[float], confidence: float = 0.95) -> float:
        """Calculate Value at Risk (simplified)"""
        # Simplified VaR calculation
        # In practice, you'd use historical price data and correlations

        portfolio_value = sum(holding.market_value for holding in holdings)

        # Assume average volatility of 25% annually
        daily_volatility = 0.25 / np.sqrt(252)
        z_score = 1.65  # 95% confidence

        var = portfolio_value * daily_volatility * z_score
        return var

    def calculate_sharpe_ratio(self, holdings: List, risk_free_rate: float = 0.06) -> float:
        """Calculate Sharpe ratio (simplified)"""
        # Simplified calculation using current P&L
        total_return = sum(holding.pnl_percent for holding in holdings) / len(holdings) / 100

        # Assume portfolio volatility of 20%
        portfolio_volatility = 0.20

        sharpe = (total_return - risk_free_rate) / portfolio_volatility
        return sharpe

    def calculate_max_drawdown(self, holdings: List) -> float:
        """Calculate maximum drawdown (simplified)"""
        # Simplified: use current unrealized losses as proxy
        max_loss = min((holding.pnl_percent for holding in holdings), default=0)
        return abs(max_loss)

    def suggest_position_size(self, account_value: float, stock_price: float,
                            risk_per_trade: float = 0.02, stop_loss_percent: float = 0.05) -> int:
        """Suggest optimal position size based on risk management"""

        risk_amount = account_value * risk_per_trade
        risk_per_share = stock_price * stop_loss_percent

        if risk_per_share == 0:
            return 0

        suggested_quantity = int(risk_amount / risk_per_share)
        return max(1, suggested_quantity)  # At least 1 share

class MarketIntelligence:
    """Market Intelligence and Sentiment Analysis"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def get_sector_performance(self) -> Dict[str, float]:
        """Get sector-wise performance (mock data for now)"""
        # In practice, this would fetch real sector indices
        return {
            'IT': 2.5,
            'Banking': 1.8,
            'Pharma': -0.5,
            'FMCG': 0.8,
            'Auto': -1.2,
            'Energy': 3.2,
            'Metals': 2.8
        }

    def analyze_market_regime(self, nifty_prices: List[float]) -> str:
        """Analyze current market regime"""
        if len(nifty_prices) < 50:
            return "NEUTRAL"

        sma_20 = np.mean(nifty_prices[-20:])
        sma_50 = np.mean(nifty_prices[-50:])
        current_price = nifty_prices[-1]

        if current_price > sma_20 > sma_50:
            return "BULL_MARKET"
        elif current_price < sma_20 < sma_50:
            return "BEAR_MARKET"
        else:
            return "SIDEWAYS"

    def get_volatility_index(self) -> float:
        """Get market volatility index (VIX equivalent)"""
        # Mock VIX data - in practice, fetch from India VIX
        return np.random.uniform(15, 25)  # Typical VIX range

class SmartAlerts:
    """Advanced Alerting System"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def check_breakout_alerts(self, prices: List[float], volume: List[int] = None) -> List[Dict]:
        """Detect breakout patterns"""
        alerts = []

        if len(prices) < 20:
            return alerts

        current_price = prices[-1]
        recent_high = max(prices[-20:])
        recent_low = min(prices[-20:])

        # Breakout above resistance
        if current_price > recent_high * 1.02:  # 2% above recent high
            alerts.append({
                'type': 'BREAKOUT_UP',
                'message': f'Price broke above resistance at ₹{recent_high:.2f}',
                'strength': 'HIGH',
                'action': 'Consider buying on momentum'
            })

        # Breakdown below support
        elif current_price < recent_low * 0.98:  # 2% below recent low
            alerts.append({
                'type': 'BREAKDOWN',
                'message': f'Price broke below support at ₹{recent_low:.2f}',
                'strength': 'HIGH',
                'action': 'Consider selling or stop-loss'
            })

        return alerts

    def check_volume_alerts(self, volumes: List[int], avg_volume: float) -> List[Dict]:
        """Detect unusual volume activity"""
        alerts = []

        if not volumes or len(volumes) == 0:
            return alerts

        current_volume = volumes[-1]

        # Unusual high volume
        if current_volume > avg_volume * 2:  # 2x average volume
            alerts.append({
                'type': 'VOLUME_SPIKE',
                'message': f'Unusual high volume: {current_volume:,.0f} (Avg: {avg_volume:,.0f})',
                'strength': 'HIGH',
                'action': 'Monitor for news or momentum'
            })

        return alerts

def main():
    """Test the advanced analytics"""
    # Sample price data
    prices = [100, 102, 98, 105, 103, 107, 110, 108, 112, 115, 113, 118, 120, 116, 122, 125, 121, 128, 130, 127]

    # Test technical analysis
    analyzer = TechnicalAnalyzer()
    signal = analyzer.generate_technical_signal(prices)

    print("Technical Analysis Result:")
    print(f"Signal: {signal.signal_type}")
    print(f"Strength: {signal.strength:.1f}")
    print(f"Reasoning: {signal.reasoning}")
    print(f"RSI: {signal.indicators['rsi']:.1f}")

    # Test risk management
    print("\nRisk Management Features Available:")
    risk_manager = RiskManager()
    print("- Portfolio Beta calculation")
    print("- Value at Risk (VaR)")
    print("- Position sizing suggestions")
    print("- Concentration risk analysis")

if __name__ == "__main__":
    main()