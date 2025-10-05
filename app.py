import streamlit as st
from web3 import Web3

# --- CONFIG ---
INFURA_URL = "https://sepolia.infura.io/v3/a65f8eaa88af4bea827c869d1a47767b"  
CONTRACT_ADDRESS = "0x7407344Cb4Ea207d808A8495362d37CCd306ceb6"  

ABI = [
	{   
		"anonymous": False,
		"inputs": [
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "address",
				"name": "owner",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			}
		],
		"name": "CreditIssued",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "address",
				"name": "owner",
				"type": "address"
			}
		],
		"name": "CreditRetired",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "address",
				"name": "from",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "address",
				"name": "to",
				"type": "address"
			}
		],
		"name": "CreditTransferred",
		"type": "event"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "to",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			}
		],
		"name": "issueCredit",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			}
		],
		"name": "retireCredit",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			},
			{
				"internalType": "address",
				"name": "to",
				"type": "address"
			}
		],
		"name": "transferCredit",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"name": "credits",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "id",
				"type": "uint256"
			},
			{
				"internalType": "address",
				"name": "owner",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			},
			{
				"internalType": "bool",
				"name": "retired",
				"type": "bool"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "nextId",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	}
]


# --- CONNECT TO BLOCKCHAIN ---
web3 = Web3(Web3.HTTPProvider(INFURA_URL))
contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

st.title("🌿 Blockchain Carbon Credit Demo")
st.write("Issue, Transfer, and Retire Carbon Credits on Ethereum Sepolia Testnet")

# --- USER LOGIN ---
private_key = st.text_input("🔑 Enter your Private Key (Testnet Only)", type="password")
if private_key:
    account = web3.eth.account.from_key(private_key)
    st.success(f"Connected as: {account.address}")
else:
    st.warning("Please enter your private key to continue.")
    st.stop()

# --- Show current total ---
try:
    current_id = contract.functions.nextId().call()
    if current_id > 0:
        st.info(f"✅ {current_id} credits have been issued so far. "
                f"You can view IDs from **1 to {current_id}**.")
    else:
        st.info("No credits issued yet. Be the first to issue one!")
except Exception as e:
    st.warning(f"Couldn't fetch contract info: {e}")

# --- ACTION SELECTOR ---
action = st.selectbox("Select Action", ["View Credit", "Issue Credit", "Transfer Credit", "Retire Credit"])

# --- ACTION HANDLERS ---
if action == "View Credit":
    id = st.number_input("Enter Credit ID", min_value=1)
    if st.button("View"):
        try:
            credit = contract.functions.credits(id).call()
            st.json({
                "id": credit[0],
                "owner": credit[1],
                "amount (tons CO₂)": credit[2],
                "retired": credit[3]
            })
        except Exception as e:
            st.error(f"Credit not found or error fetching data: {e}")

elif action == "Issue Credit":
    to = st.text_input("Receiver Address")
    amount = st.number_input("Amount (tons of CO₂)", min_value=1)
    if st.button("Issue"):
        txn = contract.functions.issueCredit(to, amount).build_transaction({
            'from': account.address,
            'nonce': web3.eth.get_transaction_count(account.address),
            'gas': 2000000,
            'gasPrice': web3.to_wei('5', 'gwei')
        })
        signed_txn = web3.eth.account.sign_transaction(txn, private_key)
        tx_hash = web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        st.success(f"Issued successfully! View on [Etherscan](https://sepolia.etherscan.io/tx/{web3.to_hex(tx_hash)})")

elif action == "Transfer Credit":
    id = st.number_input("Credit ID", min_value=1)
    to = st.text_input("New Owner Address")
    if st.button("Transfer"):
        txn = contract.functions.transferCredit(id, to).build_transaction({
            'from': account.address,
            'nonce': web3.eth.get_transaction_count(account.address),
            'gas': 2000000,
            'gasPrice': web3.to_wei('5', 'gwei')
        })
        signed_txn = web3.eth.account.sign_transaction(txn, private_key)
        tx_hash = web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        st.success(f"Transferred! View on [Etherscan](https://sepolia.etherscan.io/tx/{web3.to_hex(tx_hash)})")

elif action == "Retire Credit":
    id = st.number_input("Credit ID", min_value=1)
    if st.button("Retire"):
        txn = contract.functions.retireCredit(id).build_transaction({
            'from': account.address,
            'nonce': web3.eth.get_transaction_count(account.address),
            'gas': 2000000,
            'gasPrice': web3.to_wei('5', 'gwei')
        })
        signed_txn = web3.eth.account.sign_transaction(txn, private_key)
        tx_hash = web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        st.success(f"Retired! View on [Etherscan](https://sepolia.etherscan.io/tx/{web3.to_hex(tx_hash)})")
