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


