#!/usr/bin/env python3
"""
Setup and installation script for Kotak Portfolio Manager
"""

import subprocess
import sys
import os
import json

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements. Please install manually:")
        print("pip install -r requirements.txt")
        return False
    return True

def setup_config():
    """Setup configuration file"""
    config_file = "config.json"

    if os.path.exists(config_file):
        print(f"Configuration file {config_file} already exists.")
        update = input("Do you want to update it? (y/n): ").lower().strip()
        if update != 'y':
            return True

    print("\n📋 Setting up Kotak Neo API Configuration")
    print("=" * 50)

    # Load existing config or create new
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
    except:
        config = {
            "credentials": {},
            "notification": {
                "email_enabled": True,
                "email_smtp": "smtp.gmail.com",
                "email_port": 587
            },
            "trading": {
                "profit_threshold": 10.0,
                "loss_threshold": -5.0,
                "price_change_threshold": 5.0
            }
        }

    # Get Kotak Neo API credentials
    print("\n🔑 Kotak Neo API Credentials:")
    print("(You can get these from your Kotak Neo account)")

    config["credentials"]["consumer_key"] = input("Enter Consumer Key: ").strip()
    config["credentials"]["consumer_secret"] = input("Enter Consumer Secret: ").strip()
    config["credentials"]["mobile_number"] = input("Enter Mobile Number: ").strip()
    config["credentials"]["password"] = input("Enter Password: ").strip()

    # Environment
    env = input("Enter Environment (prod/uat) [prod]: ").strip().lower()
    config["credentials"]["environment"] = env if env in ["prod", "uat"] else "prod"

    # Email configuration
    print("\n📧 Email Notification Setup:")
    email_enabled = input("Enable email notifications? (y/n) [y]: ").strip().lower()
    config["notification"]["email_enabled"] = email_enabled != 'n'

    if config["notification"]["email_enabled"]:
        config["notification"]["email_user"] = input("Enter your Gmail address: ").strip()
        config["notification"]["email_password"] = input("Enter Gmail App Password: ").strip()
        config["notification"]["notification_email"] = input("Enter notification recipient email: ").strip()

    # Trading parameters
    print("\n📊 Trading Parameters:")
    try:
        profit_threshold = float(input("Profit threshold % for sell alerts [10.0]: ") or "10.0")
        config["trading"]["profit_threshold"] = profit_threshold

        loss_threshold = float(input("Loss threshold % for review [-5.0]: ") or "-5.0")
        config["trading"]["loss_threshold"] = loss_threshold

        price_threshold = float(input("Price change threshold % for alerts [5.0]: ") or "5.0")
        config["trading"]["price_change_threshold"] = price_threshold
    except ValueError:
        print("Using default trading parameters")

    # Save configuration
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        print(f"✅ Configuration saved to {config_file}")
        return True
    except Exception as e:
        print(f"❌ Failed to save configuration: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Kotak Portfolio Manager Setup")
    print("=" * 40)

    # Install requirements
    if not install_requirements():
        print("Setup failed. Please install requirements manually and try again.")
        return

    # Setup configuration
    if not setup_config():
        print("Setup failed. Please check your configuration.")
        return

    print("\n✅ Setup completed successfully!")
    print("\nNext steps:")
    print("1. Verify your config.json file has correct credentials")
    print("2. Run the portfolio manager: python kotak_portfolio_manager.py")
    print("\n⚠️  Security Note:")
    print("- Keep your config.json file secure and don't share it")
    print("- Consider using environment variables for sensitive data")

if __name__ == "__main__":
    main()