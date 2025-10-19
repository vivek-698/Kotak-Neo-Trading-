#!/usr/bin/env python3
"""
Simple Web Dashboard for Portfolio Manager
Provides a web interface to view portfolio status and analytics
"""

from flask import Flask, render_template, jsonify, request
import json
from datetime import datetime
from enhanced_portfolio_manager import EnhancedPortfolioManager
import threading
import time
import os

app = Flask(__name__)

# Global variables
portfolio_manager = None
portfolio_data = {}
last_update = None

def background_updater():
    """Background thread to update portfolio data"""
    global portfolio_data, last_update

    while True:
        try:
            if portfolio_manager and portfolio_manager.portfolio_data:
                # Update live prices
                portfolio_manager.update_live_prices()

                # Generate portfolio summary
                portfolio_summary = {
                    'total_holdings': len(portfolio_manager.portfolio_data),
                    'total_investment': sum(stock.holding_cost for stock in portfolio_manager.portfolio_data),
                    'current_value': sum(stock.market_value for stock in portfolio_manager.portfolio_data),
                    'total_pnl': sum(stock.pnl for stock in portfolio_manager.portfolio_data),
                    'total_pnl_percent': 0
                }

                if portfolio_summary['total_investment'] > 0:
                    portfolio_summary['total_pnl_percent'] = (portfolio_summary['total_pnl'] / portfolio_summary['total_investment']) * 100

                # Stock details with technical analysis
                stocks = []
                for stock in portfolio_manager.portfolio_data:
                    analysis = portfolio_manager.analyze_stock_with_technicals(stock)

                    stocks.append({
                        'symbol': stock.symbol,
                        'quantity': stock.quantity,
                        'avg_price': stock.avg_price,
                        'current_price': stock.current_price,
                        'market_value': stock.market_value,
                        'pnl': stock.pnl,
                        'pnl_percent': stock.pnl_percent,
                        'technical_signal': analysis['technical_signal'],
                        'technical_strength': analysis['technical_strength'],
                        'recommendation': analysis['combined_recommendation'],
                        'rsi': analysis['indicators'].get('rsi', 0)
                    })

                # Market outlook
                market_outlook = portfolio_manager.get_market_outlook()

                # Risk analysis
                risk_report = portfolio_manager.generate_portfolio_risk_report()

                portfolio_data = {
                    'summary': portfolio_summary,
                    'stocks': stocks,
                    'market_outlook': market_outlook,
                    'risk_report': risk_report,
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }

                last_update = datetime.now()

        except Exception as e:
            print(f"Error in background updater: {e}")

        time.sleep(60)  # Update every minute

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/portfolio')
def get_portfolio():
    """API endpoint to get portfolio data"""
    return jsonify(portfolio_data)

@app.route('/api/login', methods=['POST'])
def api_login():
    """API endpoint for login"""
    global portfolio_manager

    data = request.get_json()
    totp = data.get('totp')

    if not totp:
        return jsonify({'success': False, 'message': 'TOTP required'}), 400

    try:
        portfolio_manager = EnhancedPortfolioManager()

        if portfolio_manager.login(totp):
            # Get initial portfolio
            portfolio_manager.get_portfolio()

            # Start background updater if not already running
            if not hasattr(api_login, 'updater_started'):
                updater_thread = threading.Thread(target=background_updater, daemon=True)
                updater_thread.start()
                api_login.updater_started = True

            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Login failed'}), 401

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/alerts')
def get_alerts():
    """API endpoint to get current alerts"""
    alerts = []

    if portfolio_manager and portfolio_manager.portfolio_data:
        for stock in portfolio_manager.portfolio_data:
            analysis = portfolio_manager.analyze_stock_with_technicals(stock)

            # Strong technical signals
            if analysis['technical_strength'] > 80:
                alerts.append({
                    'type': 'STRONG_SIGNAL',
                    'symbol': stock.symbol,
                    'message': f"{stock.symbol}: {analysis['technical_signal']} signal ({analysis['technical_strength']:.0f}%)",
                    'severity': 'high' if analysis['technical_strength'] > 90 else 'medium'
                })

            # Breakout alerts
            for breakout in analysis.get('breakout_alerts', []):
                alerts.append({
                    'type': 'BREAKOUT',
                    'symbol': stock.symbol,
                    'message': breakout['message'],
                    'severity': 'high'
                })

    return jsonify(alerts)

# Create templates directory and HTML template
def create_dashboard_template():
    """Create the dashboard HTML template"""

    templates_dir = '/Users/rvivek/AI USECASES/Kotak Api/templates'
    os.makedirs(templates_dir, exist_ok=True)

    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kotak Portfolio Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f5f5f5;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }

        .login-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
            margin-bottom: 20px;
        }

        .dashboard {
            display: none;
        }

        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }

        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }

        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
        }

        .positive { color: #4CAF50; }
        .negative { color: #f44336; }
        .neutral { color: #666; }

        .stock-table {
            width: 100%;
            border-collapse: collapse;
        }

        .stock-table th,
        .stock-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        .stock-table th {
            background-color: #f8f9fa;
            font-weight: 600;
        }

        .signal-buy { color: #4CAF50; font-weight: bold; }
        .signal-sell { color: #f44336; font-weight: bold; }
        .signal-hold { color: #666; font-weight: bold; }

        .btn {
            background: #667eea;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }

        .btn:hover {
            background: #5a67d8;
        }

        .input {
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            margin: 10px;
            width: 200px;
        }

        .alerts {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 20px;
        }

        .alert-item {
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            background: white;
        }

        .alert-high { border-left: 4px solid #f44336; }
        .alert-medium { border-left: 4px solid #ff9800; }
        .alert-low { border-left: 4px solid #4CAF50; }

        .loading {
            text-align: center;
            padding: 20px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Enhanced Kotak Portfolio Dashboard</h1>
            <p>Real-time portfolio monitoring with technical analysis</p>
        </div>

        <div id="loginSection" class="login-section">
            <h2>Login to Your Portfolio</h2>
            <p>Enter your TOTP from the authenticator app</p>
            <input type="text" id="totpInput" class="input" placeholder="Enter 6-digit TOTP" maxlength="6">
            <br>
            <button onclick="login()" class="btn">Login</button>
            <div id="loginMessage" style="margin-top: 15px;"></div>
        </div>

        <div id="dashboard" class="dashboard">
            <div id="alerts" class="alerts" style="display: none;">
                <h3>🚨 Active Alerts</h3>
                <div id="alertsList"></div>
            </div>

            <div class="stats-grid">
                <div class="stat-card">
                    <div id="totalValue" class="stat-value">₹0</div>
                    <div class="stat-label">Current Value</div>
                </div>
                <div class="stat-card">
                    <div id="totalPnl" class="stat-value">₹0</div>
                    <div class="stat-label">Total P&L</div>
                </div>
                <div class="stat-card">
                    <div id="totalPnlPercent" class="stat-value">0%</div>
                    <div class="stat-label">Return %</div>
                </div>
                <div class="stat-card">
                    <div id="totalHoldings" class="stat-value">0</div>
                    <div class="stat-label">Holdings</div>
                </div>
            </div>

            <div class="card">
                <h3>📊 Portfolio Holdings</h3>
                <div id="stocksTable">
                    <div class="loading">Loading portfolio data...</div>
                </div>
            </div>

            <div class="card">
                <h3>🌍 Market Outlook</h3>
                <div id="marketOutlook">
                    <div class="loading">Loading market data...</div>
                </div>
            </div>

            <div class="card">
                <h3>⚠️ Risk Analysis</h3>
                <div id="riskAnalysis">
                    <div class="loading">Loading risk data...</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let portfolioData = {};

        async function login() {
            const totp = document.getElementById('totpInput').value;
            const messageDiv = document.getElementById('loginMessage');

            if (!totp || totp.length !== 6) {
                messageDiv.innerHTML = '<div style="color: red;">Please enter a 6-digit TOTP</div>';
                return;
            }

            messageDiv.innerHTML = '<div style="color: blue;">🔐 Logging in...</div>';

            try {
                const response = await fetch('/api/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ totp: totp })
                });

                const result = await response.json();

                if (result.success) {
                    messageDiv.innerHTML = '<div style="color: green;">✅ Login successful!</div>';

                    setTimeout(() => {
                        document.getElementById('loginSection').style.display = 'none';
                        document.getElementById('dashboard').style.display = 'block';
                        startDataRefresh();
                    }, 1000);
                } else {
                    messageDiv.innerHTML = `<div style="color: red;">❌ ${result.message}</div>`;
                }
            } catch (error) {
                messageDiv.innerHTML = `<div style="color: red;">❌ Connection error: ${error.message}</div>`;
            }
        }

        async function refreshData() {
            try {
                // Get portfolio data
                const portfolioResponse = await fetch('/api/portfolio');
                portfolioData = await portfolioResponse.json();

                updateDashboard();

                // Get alerts
                const alertsResponse = await fetch('/api/alerts');
                const alerts = await alertsResponse.json();

                updateAlerts(alerts);

            } catch (error) {
                console.error('Error refreshing data:', error);
            }
        }

        function updateDashboard() {
            if (!portfolioData.summary) return;

            // Update summary stats
            const summary = portfolioData.summary;
            document.getElementById('totalValue').textContent = `₹${summary.current_value.toLocaleString()}`;
            document.getElementById('totalPnl').textContent = `₹${summary.total_pnl.toLocaleString()}`;
            document.getElementById('totalPnl').className = `stat-value ${summary.total_pnl >= 0 ? 'positive' : 'negative'}`;
            document.getElementById('totalPnlPercent').textContent = `${summary.total_pnl_percent.toFixed(2)}%`;
            document.getElementById('totalPnlPercent').className = `stat-value ${summary.total_pnl_percent >= 0 ? 'positive' : 'negative'}`;
            document.getElementById('totalHoldings').textContent = summary.total_holdings;

            // Update stocks table
            updateStocksTable();

            // Update market outlook
            updateMarketOutlook();

            // Update risk analysis
            updateRiskAnalysis();
        }

        function updateStocksTable() {
            const stocks = portfolioData.stocks || [];

            let tableHTML = `
                <table class="stock-table">
                    <thead>
                        <tr>
                            <th>Symbol</th>
                            <th>Quantity</th>
                            <th>Avg Price</th>
                            <th>Current Price</th>
                            <th>Market Value</th>
                            <th>P&L</th>
                            <th>P&L %</th>
                            <th>Technical</th>
                            <th>RSI</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
            `;

            stocks.forEach(stock => {
                const pnlClass = stock.pnl_percent >= 0 ? 'positive' : 'negative';
                const signalClass = stock.technical_signal === 'BUY' ? 'signal-buy' :
                                  stock.technical_signal === 'SELL' ? 'signal-sell' : 'signal-hold';

                tableHTML += `
                    <tr>
                        <td><strong>${stock.symbol}</strong></td>
                        <td>${stock.quantity}</td>
                        <td>₹${stock.avg_price.toFixed(2)}</td>
                        <td>₹${stock.current_price.toFixed(2)}</td>
                        <td>₹${stock.market_value.toLocaleString()}</td>
                        <td class="${pnlClass}">₹${stock.pnl.toLocaleString()}</td>
                        <td class="${pnlClass}">${stock.pnl_percent.toFixed(2)}%</td>
                        <td class="${signalClass}">${stock.technical_signal} (${stock.technical_strength.toFixed(0)}%)</td>
                        <td>${stock.rsi.toFixed(0)}</td>
                        <td><strong>${stock.recommendation}</strong></td>
                    </tr>
                `;
            });

            tableHTML += '</tbody></table>';
            document.getElementById('stocksTable').innerHTML = tableHTML;
        }

        function updateMarketOutlook() {
            const market = portfolioData.market_outlook;
            if (!market) return;

            document.getElementById('marketOutlook').innerHTML = `
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Market Regime:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${market.market_regime}</span>
                    </div>
                    <div>
                        <strong>Sentiment:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${market.market_sentiment}</span>
                    </div>
                    <div>
                        <strong>VIX:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${market.volatility_index.toFixed(1)}</span>
                    </div>
                    <div>
                        <strong>Recommendation:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${market.trading_recommendation}</span>
                    </div>
                </div>
            `;
        }

        function updateRiskAnalysis() {
            const risk = portfolioData.risk_report;
            if (!risk) return;

            document.getElementById('riskAnalysis').innerHTML = `
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Risk Level:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${risk.risk_score}</span>
                    </div>
                    <div>
                        <strong>Portfolio Beta:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${risk.risk_metrics.portfolio_beta.toFixed(2)}</span>
                    </div>
                    <div>
                        <strong>Concentration Risk:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">${risk.risk_metrics.concentration_risk.toFixed(1)}%</span>
                    </div>
                    <div>
                        <strong>Available Cash:</strong><br>
                        <span style="font-size: 1.2em; color: #667eea;">₹${risk.available_cash.toLocaleString()}</span>
                    </div>
                </div>
            `;
        }

        function updateAlerts(alerts) {
            const alertsDiv = document.getElementById('alerts');
            const alertsList = document.getElementById('alertsList');

            if (alerts.length === 0) {
                alertsDiv.style.display = 'none';
                return;
            }

            alertsDiv.style.display = 'block';

            let alertsHTML = '';
            alerts.forEach(alert => {
                alertsHTML += `
                    <div class="alert-item alert-${alert.severity}">
                        <strong>${alert.symbol}</strong>: ${alert.message}
                    </div>
                `;
            });

            alertsList.innerHTML = alertsHTML;
        }

        function startDataRefresh() {
            // Initial load
            refreshData();

            // Refresh every 30 seconds
            setInterval(refreshData, 30000);
        }

        // Allow login with Enter key
        document.getElementById('totpInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                login();
            }
        });
    </script>
</body>
</html>'''

    with open(f'{templates_dir}/dashboard.html', 'w') as f:
        f.write(html_content)

def main():
    """Run the web dashboard"""

    print("🌐 Starting Portfolio Web Dashboard")
    print("=" * 40)

    # Create template
    create_dashboard_template()

    print("Dashboard will be available at: http://localhost:5000")
    print("Use your TOTP to login and view real-time portfolio data")

    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == "__main__":
    main()