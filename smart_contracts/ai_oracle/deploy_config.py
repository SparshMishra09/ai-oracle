import logging
import algokit_utils
from algokit_utils import PaymentParams, AlgoAmount, CommonAppCallParams

logger = logging.getLogger(__name__)

def deploy() -> None:
    from smart_contracts.artifacts.ai_oracle.ai_oracle_client import (
        AiOracleFactory,
        RequestDataArgs,
        SubmitAnswerArgs,
    )

    algorand = algokit_utils.AlgorandClient.from_environment()
    deployer = algorand.account.from_environment("DEPLOYER")
    
    # Let's create a separate account for the AI Provider
    ai_provider = algorand.account.random()
    # We need to fund the AI provider so it can pay for its own transaction fees
    algorand.send.payment(
        PaymentParams(
            sender=deployer.address,
            receiver=ai_provider.address,
            amount=AlgoAmount(algo=1)
        )
    )

    factory = algorand.client.get_typed_app_factory(
        AiOracleFactory, default_sender=deployer.address
    )

    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.AppendApp,
        on_schema_break=algokit_utils.OnSchemaBreak.AppendApp,
    )
    
    logger.info(f"AI Oracle deployed with App ID: {app_client.app_id}")

    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        # Fund the contract with 1 ALGO for MBR
        algorand.send.payment(
            PaymentParams(
                amount=AlgoAmount(algo=1),
                sender=deployer.address,
                receiver=app_client.app_address,
            )
        )
        logger.info(f"Funded AI Oracle contract with 1 ALGO")

    # --- ACT 1: The User Requests Data ---
    question = "What is the BTC price?"
    bounty_amount = AlgoAmount(algo=2)
    
    logger.info(f"User is requesting data: '{question}' with a {bounty_amount.algo} ALGO bounty")
    
    payment_txn = algorand.create_transaction.payment(
        PaymentParams(
            sender=deployer.address,
            receiver=app_client.app_address,
            amount=bounty_amount,
        )
    )

    app_client.send.request_data(args=RequestDataArgs(question=question, payment=payment_txn))
    logger.info("Request successfully posted to the blockchain")

    # --- ACT 2: The AI Agent Submits an Answer ---
    answer = "BTC is $65,000"
    logger.info(f"AI Provider ({ai_provider.address}) is submitting answer: '{answer}'")
    
    # We switch the sender to the AI Provider for this call
    app_client.send.submit_answer(
        args=SubmitAnswerArgs(answer=answer),
        params=CommonAppCallParams(sender=ai_provider.address, signer=ai_provider.signer)
    )
    logger.info("Answer successfully submitted by AI")

    # --- ACT 3: The User Approves and Pays ---
    logger.info("User is approving the answer and releasing the bounty...")
    
    # The payout call involves an inner transaction, so we need extra fees (2000 microAlgos total)
    app_client.send.approve_and_pay(
        params=CommonAppCallParams(
            static_fee=AlgoAmount(micro_algo=2000)
        )
    )
    logger.info("Bounty successfully released to AI Provider!")

    # --- VERIFICATION ---
    ai_balance = algorand.account.get_information(ai_provider.address).amount
    logger.info(f"AI Provider final balance: {ai_balance.algo} ALGO")
    
    contract_balance = algorand.account.get_information(app_client.app_address).amount
    logger.info(f"Contract remaining balance: {contract_balance.algo} ALGO")
