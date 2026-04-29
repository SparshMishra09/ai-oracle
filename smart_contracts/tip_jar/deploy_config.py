import logging
import algokit_utils
from algokit_utils import PaymentParams, AlgoAmount

logger = logging.getLogger(__name__)

# define deployment behaviour based on supplied app spec
def deploy() -> None:
    from smart_contracts.artifacts.tip_jar.tip_jar_client import (
        TipJarFactory,
        TipArgs,
    )

    algorand = algokit_utils.AlgorandClient.from_environment()
    deployer = algorand.account.from_environment("DEPLOYER")

    factory = algorand.client.get_typed_app_factory(
        TipJarFactory, default_sender=deployer.address
    )

    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.AppendApp,
        on_schema_break=algokit_utils.OnSchemaBreak.AppendApp,
    )

    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        # Fund the contract with 1 ALGO to cover MBR
        algorand.send.payment(
            PaymentParams(
                amount=AlgoAmount(algo=1),
                sender=deployer.address,
                receiver=app_client.app_address,
            )
        )
        logger.info(f"Funded TipJar contract with 1 ALGO")

    # Let's test the TipJar
    # 1. Send a tip
    tip_amount = AlgoAmount(algo=0.5)
    
    # We need to send a payment transaction along with the app call
    # In AlgoKit Utils v3+, we can pass the payment as an argument
    payment_txn = algorand.create_transaction.payment(
        PaymentParams(
            sender=deployer.address,
            receiver=app_client.app_address,
            amount=tip_amount,
        )
    )

    app_client.send.tip(args=TipArgs(payment=payment_txn))
    logger.info(f"Successfully sent a tip of 0.5 ALGO")

    # 2. Check balance
    balance = algorand.account.get_information(app_client.app_address).amount
    logger.info(f"Current TipJar balance: {balance.algo} ALGO")

    # 3. Withdraw
    # We need to cover the fee for the inner transaction (1000 microAlgos)
    # plus the fee for the app call itself (1000 microAlgos).
    app_client.send.withdraw(
        params=algokit_utils.CommonAppCallParams(
            static_fee=algokit_utils.AlgoAmount(micro_algo=2000)
        )
    )
    logger.info(f"Successfully withdrawn funds from TipJar")

    # 4. Check balance again
    final_balance = algorand.account.get_information(app_client.app_address).amount
    logger.info(f"Final TipJar balance: {final_balance.algo} ALGO")
