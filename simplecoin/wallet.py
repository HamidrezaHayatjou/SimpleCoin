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

def wallet():
    response = None

    while response not in ["1", "2", "3", "4", "5"]:
        response = input(
            """What do you want to do?
1. Generate new wallet
2. Send coins to another wallet
3. Check blockchain
4. Check wallet balance
5. Quit

Selection: """
        )

    if response == "1":
        print("""
=========================================
IMPORTANT: save these credentials safely.
=========================================
""")
        generate_ECDSA_keys()

    elif response == "2":
        addr_from = input("Sender wallet address:\n").strip()
        private_key = input("Private key:\n").strip()
        addr_to = input("Destination wallet address:\n").strip()
        amount = input("Amount:\n").strip()

        print("\nTransaction Summary")
        print("-------------------")
        print(f"From   : {addr_from}")
        print(f"To     : {addr_to}")
        print(f"Amount : {amount}")

        confirm = input("\nProceed? [y/n]: ")
        if confirm.lower() == "y":
            send_transaction(addr_from, private_key, addr_to, amount)

    elif response == "3":
        check_transactions()
        return wallet()

    elif response == "4":
        address = input("Wallet address:\n").strip()
        try:
            res = requests.get(
                f"{load_node_url()}/blocks",
                timeout=REQUEST_TIMEOUT
            )

            chain = res.json()

            balance = 0.0

            for block in chain:
                txs = block.get("transactions", [])

                for tx in txs:
                    if tx.get("to") == address:
                        balance += float(tx.get("amount", 0))

                    if tx.get("from") == address:
                        balance -= float(tx.get("amount", 0))

            print(f"\nCurrent balance: {balance}\n")

        except Exception as e:
            print(f"Unable to calculate balance: {e}")

        return wallet()

    else:
        quit()

def send_transaction(addr_from, private_key, addr_to, amount):

    if len(private_key) != 64:
        print("Invalid private key length.")
        return

    try:
        amount = float(amount)

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

    except ValueError:
        print("Invalid amount.")
        return

    try:
        base64.b64decode(addr_from)
        base64.b64decode(addr_to)
    except Exception:
        print("Invalid wallet address.")
        return

    signature, message = sign_ECDSA_msg(
        private_key,
        addr_from,
        addr_to,
        amount
    )

    payload = {
        "from": addr_from,
        "to": addr_to,
        "amount": amount,
        "signature": signature.decode(),
        "message": message
    }

    try:
        res = requests.post(
            f"{load_node_url()}/txion",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=REQUEST_TIMEOUT
        )

        print(res.text)

        with open("wallet.log", "a") as log:
            log.write(
                f"{datetime.now()} | "
                f"FROM={addr_from[:12]}... "
                f"TO={addr_to[:12]}... "
                f"AMOUNT={amount}\n"
            )

    except requests.Timeout:
        print("Request timeout.")

    except requests.ConnectionError:
        print("Cannot connect to blockchain node.")

    except Exception as e:
        print(f"Transaction failed: {e}")

def check_transactions():
    try:
        res = requests.get(
            f"{load_node_url()}/blocks",
            timeout=REQUEST_TIMEOUT
        )

        parsed = res.json()

        print("\nBlockchain Summary")
        print("------------------")
        print(f"Blocks: {len(parsed)}")

        tx_count = 0

        for block in parsed:
            tx_count += len(block.get("transactions", []))

        print(f"Transactions: {tx_count}")

        show_full = input(
            "\nShow full blockchain? [y/n]: "
        )

        if show_full.lower() == "y":
            print(json.dumps(parsed, indent=4))

    except requests.ConnectionError:
        print(
            "Connection error. "
            "Make sure miner.py is running."
        )

    except Exception as e:
        print(f"Error: {e}")

def generate_ECDSA_keys():

    sk = ecdsa.SigningKey.generate(
        curve=ecdsa.SECP256k1
    )

    private_key = sk.to_string().hex()

    vk = sk.get_verifying_key()

    public_key = vk.to_string().hex()

    public_key = base64.b64encode(
        bytes.fromhex(public_key)
    )

    filename = input(
        "Write the name of your new address: "
    ) + ".txt"

    with open(filename, "w") as f:
        f.write(
            f"Private key: {private_key}\n"
            f"Wallet address / Public key: "
            f"{public_key.decode()}"
        )

    print(
        f"Wallet saved to {filename}"
    )

def sign_ECDSA_msg(
    private_key,
    addr_from=None,
    addr_to=None,
    amount=None
):

    timestamp = str(round(time.time()))

    message_dict = {
        "from": addr_from,
        "to": addr_to,
        "amount": amount,
        "timestamp": timestamp
    }

    message = json.dumps(
        message_dict,
        sort_keys=True
    )

    sk = ecdsa.SigningKey.from_string(
        bytes.fromhex(private_key),
        curve=ecdsa.SECP256k1
    )

    signature = base64.b64encode(
        sk.sign(message.encode())
    )

    return signature, message

if __name__ == "__main__":

    print("""
=========================================
 SIMPLE COIN v2.0 - ENHANCED WALLET
=========================================
Node: {}
=========================================
""".format(load_node_url()))

    wallet()

    input("Press ENTER to exit...")
