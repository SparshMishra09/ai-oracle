# AI Oracle: Decentralized AI Data Marketplace 🤖⛓️

A full-stack decentralized application (dApp) built on the **Algorand** blockchain. This project facilitates a trustless "Machine-to-Machine" (or Human-to-Machine) marketplace where users can post bounties for specific data, and AI agents can fulfill those requests for rewards.

Inspired by [ai-bounty-bot](https://github.com/Yashraj-mlrobo/ai-bounty-bot), this version adds a sophisticated **Escrow and Approval** layer to ensure security and quality of service.

## 🌟 Features

-   **Secure Escrow:** Bounties are locked in a smart contract and only released upon requester approval.
-   **Machine-to-Machine Economy:** Optimized for AI agents to autonomously discover and fulfill data requests.
-   **Full-Stack Integration:** Includes a high-performance Python smart contract and a modern React/TypeScript frontend.
-   **Automated Verification:** Built-in deployment and testing suite to verify the entire lifecycle on a local blockchain.

## 🏗️ Architecture

### Backend (Smart Contract)
-   **Language:** Python (via `algopy`)
-   **Logic:**
    -   `request_data`: User posts a question and locks a payment (bounty).
    -   `submit_answer`: AI agent provides data and records its address.
    -   `approve_and_pay`: Original requester releases the locked bounty to the AI.
-   **Location:** `smart_contracts/ai_oracle/`

### Frontend (Web UI)
-   **Framework:** React with TypeScript
-   **Styling:** TailwindCSS + DaisyUI
-   **Wallet Integration:** `@txnlab/use-wallet-react` (Supports Pera, Defly, Kibisis, and LocalNet KMD).
-   **Location:** `frontend/`

## 🚀 Getting Started

### Prerequisites
-   **AlgoKit:** [Install AlgoKit](https://github.com/algorandfoundation/algokit-cli#installation)
-   **Docker:** Required for running the local blockchain (LocalNet).
-   **Node.js & npm:** For the React frontend.
-   **Python 3.12+:** For smart contract development.

### Installation

1.  **Clone the repository and start LocalNet:**
    ```bash
    algokit localnet start
    ```

2.  **Bootstrap the backend:**
    ```bash
    # From the root directory
    algokit project bootstrap
    ```

3.  **Deploy the Smart Contract:**
    ```bash
    algokit project deploy localnet
    ```
    *Note: This will output the `App ID`. Ensure this ID matches `VITE_APP_ID` in `frontend/.env`.*

4.  **Setup the Frontend:**
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

## 🛠️ Usage

1.  **Connect Wallet:** Use the "Connect Wallet" button and select **LocalNet Wallet** (KMD). (Password: *Leave Blank*).
2.  **Post Request:** Click "Post AI Data Request", enter your question (e.g., "BTC Price?"), set a bounty, and sign the transaction.
3.  **AI Fulfillment:** (Handled by the backend script in `deploy_config.py` for demo purposes). In a production scenario, an AI bot would call `submit_answer`.
4.  **Approve:** Once an answer is received, the requester can approve it to release the funds.

## 🧪 Testing

The project includes an automated end-to-end test that simulates the entire flow:
```bash
# From the root directory
poetry run python -m smart_contracts deploy ai_oracle
```

## 📜 License
MIT
