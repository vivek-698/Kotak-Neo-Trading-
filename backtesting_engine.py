#!/usr/bin/env python3
"""
Backtesting Engine for Portfolio Strategies
Test your trading strategies with historical data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import json
from dataclasses import dataclass
from advanced_analytics import TechnicalAnalyzer

@dataclass
class BacktestResult:
    initial_capital: float
    final_capital: float
    total_return: float
    total_return_percent: float
    max_drawdown: float
    sharpe_ratio: float
    win_rate: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    avg_trade_return: float

@dataclass
class Trade:
    symbol: str
    entry_date: datetime
    exit_date: datetime
    entry_price: float
    exit_price: float
    quantity: int
    trade_type: str  # 'BUY' or 'SELL'
    profit_loss: float
    profit_loss_percent: float

class BacktestingEngine:
    """Backtesting engine for portfolio strategies"""

    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}  # Current positions
        self.trades = []  # Completed trades
        self.portfolio_values = []  # Daily portfolio values
        self.technical_analyzer = TechnicalAnalyzer()

    def generate_mock_historical_data(self, symbol: str, days: int = 252) -> pd.DataFrame:
        """Generate realistic mock historical data for backtesting"""

        # Starting price
        base_price = 100.0
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), periods=days, freq='D')

        # Generate realistic price movements
        returns = np.random.normal(0.0008, 0.02, days)  # 0.08% daily return, 2% volatility

        # Add some trends and cycles
        trend = np.sin(np.arange(days) * 2 * np.pi / 50) * 0.001  # 50-day cycle
        momentum = np.cumsum(np.random.normal(0, 0.001, days))  # Random momentum

        returns += trend + momentum

        # Calculate prices
        prices = [base_price]
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))

        # Generate volume data
        volumes = np.random.lognormal(10, 0.5, days).astype(int)

        # Create OHLC data
        highs = [p * np.random.uniform(1.000, 1.025) for p in prices]
        lows = [p * np.random.uniform(0.975, 1.000) for p in prices]
        opens = [p * np.random.uniform(0.995, 1.005) for p in prices]

        df = pd.DataFrame({
            'Date': dates,
            'Open': opens,
            'High': highs,
            'Low': lows,
            'Close': prices,
            'Volume': volumes
        })

        return df

    def rsi_strategy(self, data: pd.DataFrame, rsi_buy: int = 30, rsi_sell: int = 70) -> List[Dict]:
        """RSI-based trading strategy"""

        signals = []
        prices = data['Close'].tolist()

        for i in range(20, len(data)):  # Start after enough data for RSI
            current_prices = prices[:i+1]
            rsi = self.technical_analyzer.calculate_rsi(current_prices)

            date = data.iloc[i]['Date']
            price = data.iloc[i]['Close']

            if rsi < rsi_buy:
                signals.append({
                    'date': date,
                    'action': 'BUY',
                    'price': price,
                    'indicator': f'RSI_{rsi:.1f}'
                })
            elif rsi > rsi_sell:
                signals.append({
                    'date': date,
                    'action': 'SELL',
                    'price': price,
                    'indicator': f'RSI_{rsi:.1f}'
                })

        return signals

    def moving_average_crossover_strategy(self, data: pd.DataFrame,
                                        fast_ma: int = 20, slow_ma: int = 50) -> List[Dict]:
        """Moving average crossover strategy"""

        signals = []
        prices = data['Close'].tolist()

        for i in range(slow_ma, len(data)):
            current_prices = prices[:i+1]

            ma_fast = self.technical_analyzer.calculate_sma(current_prices, fast_ma)
            ma_slow = self.technical_analyzer.calculate_sma(current_prices, slow_ma)

            # Previous MAs for crossover detection
            prev_prices = prices[:i]
            prev_ma_fast = self.technical_analyzer.calculate_sma(prev_prices, fast_ma)
            prev_ma_slow = self.technical_analyzer.calculate_sma(prev_prices, slow_ma)

            date = data.iloc[i]['Date']
            price = data.iloc[i]['Close']

            # Bullish crossover (fast MA crosses above slow MA)
            if prev_ma_fast <= prev_ma_slow and ma_fast > ma_slow:
                signals.append({
                    'date': date,
                    'action': 'BUY',
                    'price': price,
                    'indicator': f'MA_Cross_{ma_fast:.1f}>{ma_slow:.1f}'
                })

            # Bearish crossover (fast MA crosses below slow MA)
            elif prev_ma_fast >= prev_ma_slow and ma_fast < ma_slow:
                signals.append({
                    'date': date,
                    'action': 'SELL',
                    'price': price,
                    'indicator': f'MA_Cross_{ma_fast:.1f}<{ma_slow:.1f}'
                })

        return signals

    def bollinger_band_strategy(self, data: pd.DataFrame) -> List[Dict]:
        """Bollinger Bands mean reversion strategy"""

        signals = []
        prices = data['Close'].tolist()

        for i in range(20, len(data)):
            current_prices = prices[:i+1]
            upper_bb, middle_bb, lower_bb = self.technical_analyzer.calculate_bollinger_bands(current_prices)

            date = data.iloc[i]['Date']
            price = data.iloc[i]['Close']

            # Buy when price touches lower band
            if price <= lower_bb:
                signals.append({
                    'date': date,
                    'action': 'BUY',
                    'price': price,
                    'indicator': f'BB_Lower_{lower_bb:.1f}'
                })

            # Sell when price touches upper band
            elif price >= upper_bb:
                signals.append({
                    'date': date,
                    'action': 'SELL',
                    'price': price,
                    'indicator': f'BB_Upper_{upper_bb:.1f}'
                })

        return signals

    def execute_backtest(self, symbol: str, strategy_name: str,
                        strategy_params: Dict = None) -> BacktestResult:
        """Execute backtest for a given strategy"""

        # Reset state
        self.current_capital = self.initial_capital
        self.positions = {}
        self.trades = []
        self.portfolio_values = []

        # Generate historical data
        data = self.generate_mock_historical_data(symbol, days=252)

        # Generate signals based on strategy
        if strategy_name == 'RSI':
            params = strategy_params or {'rsi_buy': 30, 'rsi_sell': 70}
            signals = self.rsi_strategy(data, **params)
        elif strategy_name == 'MA_Crossover':
            params = strategy_params or {'fast_ma': 20, 'slow_ma': 50}
            signals = self.moving_average_crossover_strategy(data, **params)
        elif strategy_name == 'Bollinger_Bands':
            signals = self.bollinger_band_strategy(data)
        else:
            raise ValueError(f"Unknown strategy: {strategy_name}")

        # Execute trades based on signals
        for signal in signals:
            self._execute_signal(signal, symbol)

        # Close any remaining positions
        if symbol in self.positions:
            last_price = data.iloc[-1]['Close']
            self._close_position(symbol, last_price, data.iloc[-1]['Date'])

        # Calculate backtest results
        return self._calculate_results()

    def _execute_signal(self, signal: Dict, symbol: str):
        """Execute a trading signal"""

        action = signal['action']
        price = signal['price']
        date = signal['date']

        # Position sizing: use 10% of capital per trade
        position_size = self.current_capital * 0.1
        quantity = int(position_size / price)

        if quantity == 0:
            return  # Not enough capital

        if action == 'BUY':
            # Open or add to long position
            if symbol not in self.positions:
                self.positions[symbol] = {
                    'quantity': quantity,
                    'entry_price': price,
                    'entry_date': date,
                    'type': 'LONG'
                }

                # Update capital
                cost = quantity * price
                self.current_capital -= cost

        elif action == 'SELL':
            # Close long position if exists
            if symbol in self.positions and self.positions[symbol]['type'] == 'LONG':
                self._close_position(symbol, price, date)

    def _close_position(self, symbol: str, exit_price: float, exit_date: datetime):
        """Close an existing position"""

        if symbol not in self.positions:
            return

        position = self.positions[symbol]
        quantity = position['quantity']
        entry_price = position['entry_price']
        entry_date = position['entry_date']

        # Calculate P&L
        if position['type'] == 'LONG':
            proceeds = quantity * exit_price
            self.current_capital += proceeds

            profit_loss = proceeds - (quantity * entry_price)
            profit_loss_percent = (profit_loss / (quantity * entry_price)) * 100

        # Record the trade
        trade = Trade(
            symbol=symbol,
            entry_date=entry_date,
            exit_date=exit_date,
            entry_price=entry_price,
            exit_price=exit_price,
            quantity=quantity,
            trade_type=position['type'],
            profit_loss=profit_loss,
            profit_loss_percent=profit_loss_percent
        )

        self.trades.append(trade)

        # Remove position
        del self.positions[symbol]

    def _calculate_results(self) -> BacktestResult:
        """Calculate backtest performance metrics"""

        if not self.trades:
            return BacktestResult(
                initial_capital=self.initial_capital,
                final_capital=self.current_capital,
                total_return=0,
                total_return_percent=0,
                max_drawdown=0,
                sharpe_ratio=0,
                win_rate=0,
                total_trades=0,
                winning_trades=0,
                losing_trades=0,
                avg_trade_return=0
            )

        # Basic metrics
        total_return = self.current_capital - self.initial_capital
        total_return_percent = (total_return / self.initial_capital) * 100

        # Trade statistics
        total_trades = len(self.trades)
        winning_trades = sum(1 for trade in self.trades if trade.profit_loss > 0)
        losing_trades = total_trades - winning_trades
        win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0

        # Average trade return
        trade_returns = [trade.profit_loss_percent for trade in self.trades]
        avg_trade_return = np.mean(trade_returns) if trade_returns else 0

        # Max drawdown (simplified)
        trade_values = [self.initial_capital]
        capital = self.initial_capital

        for trade in self.trades:
            capital += trade.profit_loss
            trade_values.append(capital)

        peak = trade_values[0]
        max_drawdown = 0

        for value in trade_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown

        # Sharpe ratio (simplified)
        if len(trade_returns) > 1:
            sharpe_ratio = (np.mean(trade_returns) / np.std(trade_returns)) if np.std(trade_returns) > 0 else 0
        else:
            sharpe_ratio = 0

        return BacktestResult(
            initial_capital=self.initial_capital,
            final_capital=self.current_capital,
            total_return=total_return,
            total_return_percent=total_return_percent,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            win_rate=win_rate,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            avg_trade_return=avg_trade_return
        )

    def compare_strategies(self, symbol: str, strategies: List[Dict]) -> pd.DataFrame:
        """Compare multiple strategies on the same symbol"""

        results = []

        for strategy in strategies:
            strategy_name = strategy['name']
            strategy_params = strategy.get('params', {})

            print(f"Backtesting {strategy_name}...")
            result = self.execute_backtest(symbol, strategy_name, strategy_params)

            results.append({
                'Strategy': strategy_name,
                'Parameters': str(strategy_params),
                'Final Capital': result.final_capital,
                'Total Return %': result.total_return_percent,
                'Max Drawdown %': result.max_drawdown,
                'Sharpe Ratio': result.sharpe_ratio,
                'Win Rate %': result.win_rate,
                'Total Trades': result.total_trades,
                'Avg Trade Return %': result.avg_trade_return
            })

        return pd.DataFrame(results)

def main():
    """Test the backtesting engine"""

    print("🧪 Portfolio Strategy Backtesting Engine")
    print("=" * 50)

    # Initialize backtester
    backtester = BacktestingEngine(initial_capital=100000)

    # Define strategies to test
    strategies = [
        {
            'name': 'RSI',
            'params': {'rsi_buy': 30, 'rsi_sell': 70}
        },
        {
            'name': 'RSI',
            'params': {'rsi_buy': 25, 'rsi_sell': 75}
        },
        {
            'name': 'MA_Crossover',
            'params': {'fast_ma': 10, 'slow_ma': 30}
        },
        {
            'name': 'MA_Crossover',
            'params': {'fast_ma': 20, 'slow_ma': 50}
        },
        {
            'name': 'Bollinger_Bands',
            'params': {}
        }
    ]

    # Compare strategies
    symbol = 'TEST_STOCK'
    comparison = backtester.compare_strategies(symbol, strategies)

    print(f"\nBacktest Results for {symbol}:")
    print("=" * 80)
    print(comparison.to_string(index=False))

    # Find best strategy
    best_strategy = comparison.loc[comparison['Total Return %'].idxmax()]
    print(f"\n🏆 Best Strategy: {best_strategy['Strategy']}")
    print(f"   Parameters: {best_strategy['Parameters']}")
    print(f"   Total Return: {best_strategy['Total Return %']:.2f}%")
    print(f"   Win Rate: {best_strategy['Win Rate %']:.1f}%")
    print(f"   Sharpe Ratio: {best_strategy['Sharpe Ratio']:.2f}")

if __name__ == "__main__":
    main()