"""
Enhanced SimpleCoin Wallet
- Same core function names preserved:
    wallet()
    send_transaction()
    check_transactions()
    generate_ECDSA_keys()
    sign_ECDSA_msg()

New features:
- Configurable node URL (config.json)
- Wallet balance calculation
- Address validation
- Amount validation
- Transaction logging
- Better exception handling
- Sign full transaction data
"""

import requests
import time
import base64
import ecdsa
import json
from pathlib import Path
from datetime import datetime

CONFIG_FILE = "config.json"
DEFAULT_NODE_URL = "http://localhost:5000"
REQUEST_TIMEOUT = 10

def load_node_url():
    try:
        if Path(CONFIG_FILE).exists():
            with open(CONFIG_FILE, "r") as f:
                cfg = json.load(f)
                return cfg.get("node_url", DEFAULT_NODE_URL)
    except Exception:
        pass
    return DEFAULT_NODE_URL

