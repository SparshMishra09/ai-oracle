from algopy import ARC4Contract, gtxn, Global, Txn, itxn, arc4


class TipJar(ARC4Contract):
    @arc4.abimethod()
    def tip(self, payment: gtxn.PaymentTransaction) -> None:
        """
        Accepts a tip. The payment transaction must be sent
        to this contract's address.
        """
        # Verify the payment is sent to the contract
        assert payment.receiver == Global.current_application_address
        # Verify the amount is greater than 0
        assert payment.amount > 0

    @arc4.abimethod()
    def withdraw(self) -> None:
        """
        Withdraws all funds from the contract.
        Only the creator can call this method.
        """
        # 1. Security Check: Only the creator can withdraw
        assert Txn.sender == Global.creator_address

        # 2. Calculate the withdrawable amount
        # We leave the Minimum Balance Requirement (MBR) in the contract
        contract_balance = Global.current_application_address.balance
        min_balance = Global.current_application_address.min_balance
        
        # Ensure there are funds to withdraw above the MBR
        assert contract_balance > min_balance
        withdraw_amount = contract_balance - min_balance

        # 3. Perform the withdrawal via an Inner Transaction
        itxn.Payment(
            receiver=Global.creator_address,
            amount=withdraw_amount,
            fee=0,
        ).submit()
