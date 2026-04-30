// src/components/Home.tsx
import { useWallet } from '@txnlab/use-wallet-react'
import React, { useState } from 'react'
import ConnectWallet from './components/ConnectWallet'
import Transact from './components/Transact'
import AiOracle from './components/AiOracle'

interface HomeProps {}

const Home: React.FC<HomeProps> = () => {
  const [openWalletModal, setOpenWalletModal] = useState<boolean>(false)
  const [openDemoModal, setOpenDemoModal] = useState<boolean>(false)
  const [openOracleModal, setOpenOracleModal] = useState<boolean>(false)
  const { activeAddress } = useWallet()

  const toggleWalletModal = () => {
    setOpenWalletModal(!openWalletModal)
  }

  const toggleDemoModal = () => {
    setOpenDemoModal(!openDemoModal)
  }

  const toggleOracleModal = () => {
    setOpenOracleModal(!openOracleModal)
  }

  return (
    <div className="hero min-h-screen bg-teal-400">
      <div className="hero-content text-center rounded-lg p-6 max-w-md bg-white mx-auto">
        <div className="max-w-md">
          <h1 className="text-4xl">
            AI <div className="font-bold inline">Oracle 🤖</div>
          </h1>
          <p className="py-6">
            A decentralized marketplace where users post bounties for AI-driven data.
          </p>

          <div className="grid">
            <button data-test-id="connect-wallet" className="btn btn-primary m-2" onClick={toggleWalletModal}>
              Connect Wallet
            </button>

            {activeAddress && (
              <>
                <button className="btn btn-secondary m-2" onClick={toggleOracleModal}>
                  Post AI Data Request
                </button>
                <button data-test-id="transactions-demo" className="btn m-2" onClick={toggleDemoModal}>
                  Test Transaction
                </button>
              </>
            )}
          </div>

          <ConnectWallet openModal={openWalletModal} closeModal={toggleWalletModal} />
          <Transact openModal={openDemoModal} setModalState={setOpenDemoModal} />
          <AiOracle openModal={openOracleModal} setModalState={setOpenOracleModal} />
        </div>
      </div>
    </div>
  )
}

export default Home
