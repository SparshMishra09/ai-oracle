import { algo, AlgorandClient } from '@algorandfoundation/algokit-utils'
import { useWallet } from '@txnlab/use-wallet-react'
import { useSnackbar } from 'notistack'
import { useState } from 'react'
import { AiOracleClient } from '../contracts/AiOracleClient'
import { getAlgodConfigFromViteEnvironment } from '../utils/network/getAlgoClientConfigs'

interface AiOracleInterface {
  openModal: boolean
  setModalState: (value: boolean) => void
}

const AiOracle = ({ openModal, setModalState }: AiOracleInterface) => {
  const [loading, setLoading] = useState<boolean>(false)
  const [question, setQuestion] = useState<string>('')
  const [bounty, setBounty] = useState<string>('1')

  const algodConfig = getAlgodConfigFromViteEnvironment()
  const algorand = AlgorandClient.fromConfig({ algodConfig })
  const appId = BigInt(import.meta.env.VITE_APP_ID)

  const { enqueueSnackbar } = useSnackbar()
  const { transactionSigner, activeAddress } = useWallet()

  const handleRequestData = async () => {
    setLoading(true)

    if (!transactionSigner || !activeAddress) {
      enqueueSnackbar('Please connect wallet first', { variant: 'warning' })
      setLoading(false)
      return
    }

    try {
      enqueueSnackbar('Sending request...', { variant: 'info' })

      const appClient = new AiOracleClient({
        algorand,
        appId,
        defaultSender: activeAddress,
        defaultSigner: transactionSigner,
      })

      // Create the payment transaction for the bounty
      const payment = await algorand.createTransaction.payment({
        sender: activeAddress,
        receiver: appClient.appAddress,
        amount: algo(parseFloat(bounty)),
      })

      await appClient.send.requestData({
        args: {
          question,
          payment,
        },
      })

      enqueueSnackbar('Request successfully posted!', { variant: 'success' })
      setQuestion('')
      setModalState(false)
    } catch (e) {
      console.error(e)
      enqueueSnackbar('Failed to send request', { variant: 'error' })
    }

    setLoading(false)
  }

  return (
    <dialog id="ai_oracle_modal" className={`modal ${openModal ? 'modal-open' : ''} bg-slate-200`} style={{ display: openModal ? 'block' : 'none' }}>
      <form method="dialog" className="modal-box">
        <h3 className="font-bold text-lg">Request AI Oracle Data</h3>
        <br />
        <div className="grid gap-4">
          <input
            type="text"
            placeholder="What is your question?"
            className="input input-bordered w-full"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <input
            type="number"
            placeholder="Bounty amount (ALGO)"
            className="input input-bordered w-full"
            value={bounty}
            onChange={(e) => setBounty(e.target.value)}
          />
        </div>
        <div className="modal-action grid gap-2">
          <button className="btn" onClick={() => setModalState(false)}>
            Close
          </button>
          <button
            className={`btn btn-primary ${question && bounty ? '' : 'btn-disabled'}`}
            onClick={handleRequestData}
          >
            {loading ? <span className="loading loading-spinner" /> : 'Post Request'}
          </button>
        </div>
      </form>
    </dialog>
  )
}

export default AiOracle
