#!/usr/bin/env python3
"""
Test script for Kotak Neo API v2 integration
Use this to test individual API endpoints
"""

import json
import requests
from kotak_portfolio_manager import KotakPortfolioManager

def test_login():
    """Test the login flow"""
    print("🧪 Testing Login Flow")
    print("=" * 30)

    manager = KotakPortfolioManager()

    # Get TOTP from user
    totp = input("Enter TOTP: ")

    if manager.login(totp):
        print("✅ Login successful!")
        print(f"Base URL: {manager.base_url}")
        print(f"Session Token: {manager.session_token[:20]}...")
        return manager
    else:
        print("❌ Login failed!")
        return None

def test_portfolio(manager):
    """Test portfolio fetching"""
    print("\n🧪 Testing Portfolio API")
    print("=" * 30)

    portfolio = manager.get_portfolio()

    if portfolio:
        print(f"✅ Found {len(portfolio)} holdings")
        for stock in portfolio[:3]:  # Show first 3
            print(f"  📈 {stock.symbol}: {stock.quantity} @ ₹{stock.avg_price:.2f}")
            print(f"      Current: ₹{stock.current_price:.2f} | P&L: {stock.pnl_percent:+.2f}%")
    else:
        print("❌ No portfolio data")

def test_limits(manager):
    """Test limits API"""
    print("\n🧪 Testing Limits API")
    print("=" * 30)

    limits = manager.get_limits()

    if limits:
        print("✅ Limits data retrieved:")
        print(f"  💰 Available Cash: ₹{float(limits.get('Net', 0)):,.2f}")
        print(f"  📊 Margin Used: ₹{float(limits.get('MarginUsed', 0)):,.2f}")
        print(f"  🏦 Collateral Value: ₹{float(limits.get('CollateralValue', 0)):,.2f}")
    else:
        print("❌ Failed to get limits")

def test_quotes(manager):
    """Test quotes API"""
    print("\n🧪 Testing Quotes API")
    print("=" * 30)

    if not manager.portfolio_data:
        print("❌ No portfolio data to get quotes for")
        return

    # Test with first stock
    stock = manager.portfolio_data[0]
    symbols = [stock.symbol]

    quotes = manager.get_live_quotes(symbols)

    if quotes:
        print("✅ Quotes data retrieved:")
        for symbol, data in quotes.items():
            print(f"  📊 {symbol}: ₹{data['ltp']:.2f} ({data['per_change']:+.2f}%)")
    else:
        print("❌ Failed to get quotes")

def test_positions(manager):
    """Test positions API"""
    print("\n🧪 Testing Positions API")
    print("=" * 30)

    positions = manager.get_positions()

    if positions:
        print(f"✅ Found {len(positions)} positions")
        for pos in positions[:3]:  # Show first 3
            print(f"  🎯 {pos.get('trdSym', 'N/A')}: {pos.get('qty', 0)} | P&L: ₹{pos.get('buyAmt', 0)}")
    else:
        print("❌ No positions found")

def main():
    """Main test function"""
    print("🚀 Kotak Neo API v2 Test Suite")
    print("=" * 40)

    # Test login
    manager = test_login()
    if not manager:
        return

    # Test all APIs
    test_portfolio(manager)
    test_limits(manager)
    test_quotes(manager)
    test_positions(manager)

    print("\n✅ All tests completed!")

if __name__ == "__main__":
    main()