from algopy import ARC4Contract, GlobalState, UInt64, String, Account, gtxn, Global, Txn, itxn, arc4


class AIOracle(ARC4Contract):
    def __init__(self) -> None:
        self.requester = GlobalState(Account(), description="Address of the user asking the question")
        self.provider = GlobalState(Account(), description="Address of the AI agent providing the answer")
        self.question = GlobalState(String(), description="The data being requested")
        self.answer = GlobalState(String(), description="The data provided by the AI")
        self.bounty = GlobalState(UInt64(0), description="The amount of ALGO locked in escrow")
        self.status = GlobalState(UInt64(0), description="0: Idle, 1: Requested, 2: Answered")

    @arc4.abimethod()
    def request_data(self, question: String, payment: gtxn.PaymentTransaction) -> None:
        """
        A user posts a question and locks a bounty.
        """
        # 1. Security Check: Contract must be Idle
        assert self.status.value == UInt64(0), "Contract is not Idle"
        
        # 2. Verify Payment: Payment must be sent to the contract address
        assert payment.receiver == Global.current_application_address, "Payment must be sent to contract"
        assert payment.amount > UInt64(0), "Bounty must be greater than 0"

        # 3. Store Request
        self.requester.value = payment.sender
        self.question.value = question
        self.bounty.value = payment.amount
        self.status.value = UInt64(1)

    @arc4.abimethod()
    def submit_answer(self, answer: String) -> None:
        """
        An AI agent provides an answer to the current question.
        """
        # 1. Security Check: Contract must be in Requested state
        assert self.status.value == UInt64(1), "Contract is not in Requested state"
        
        # 2. Store Answer
        self.provider.value = Txn.sender
        self.answer.value = answer
        self.status.value = UInt64(2)

    @arc4.abimethod()
    def approve_and_pay(self) -> None:
        """
        The requester approves the answer and pays the AI agent.
        """
        # 1. Security Check: Contract must be in Answered state
        assert self.status.value == UInt64(2), "Contract is not in Answered state"
        
        # 2. Security Check: Only the requester can approve
        assert Txn.sender == self.requester.value, "Only the requester can approve"

        # 3. Perform Payout via Inner Transaction
        itxn.Payment(
            receiver=self.provider.value,
            amount=self.bounty.value,
            fee=0,
        ).submit()

        # 4. Reset State
        self.status.value = UInt64(0)
        # Optional: Clear other fields to save space/gas or just leave them as they'll be overwritten
        self.question.value = String("")
        self.answer.value = String("")
        self.bounty.value = UInt64(0)
