import { useEffect, useState } from 'react'
import { endpoints } from '../services/api'
import { Zap, AlertCircle } from 'lucide-react'

export default function Opportunities() {
  const [opportunities, setOpportunities] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchOpportunities = async () => {
      try {
        const response = await endpoints.opportunities.list()
        setOpportunities(response.data)
      } catch (error) {
        console.error('Error fetching opportunities:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchOpportunities()
  }, [])

  const handleDismiss = async (id) => {
    try {
      await endpoints.opportunities.dismiss(id)
      setOpportunities(opportunities.filter(opp => opp.id !== id))
    } catch (error) {
      console.error('Error dismissing opportunity:', error)
    }
  }

  const handlePlaceBet = async (id, stake, odds) => {
    try {
      await endpoints.opportunities.placeBet(id, stake, odds)
      setOpportunities(opportunities.filter(opp => opp.id !== id))
    } catch (error) {
      console.error('Error placing bet:', error)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading opportunities...</div>
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-2">
          <Zap className="text-yellow-400" size={32} />
          Value Opportunities
        </h1>
        <p className="text-slate-400">Detected betting opportunities with positive expected value</p>
      </div>

      <div className="card">
        {opportunities.length === 0 ? (
          <div className="py-12 text-center text-slate-400">
            <AlertCircle size={48} className="mx-auto mb-4 opacity-50" />
            <p>No active opportunities at the moment</p>
          </div>
        ) : (
          <div className="space-y-4">
            {opportunities.map((opp) => (
              <div
                key={opp.id}
                className="border border-slate-600 rounded-lg p-6 hover:border-blue-500 transition"
              >
                <div className="grid grid-cols-3 gap-6 mb-4">
                  <div>
                    <p className="text-slate-400 text-sm">Market</p>
                    <p className="text-lg font-semibold text-white">{opp.market}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Selection</p>
                    <p className="text-lg font-semibold text-white">{opp.selection}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Edge (EV)</p>
                    <p className="text-lg font-semibold text-green-400">
                      {(opp.edge * 100).toFixed(2)}%
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-4 gap-4 mb-4 text-sm">
                  <div className="bg-slate-700/30 p-3 rounded">
                    <p className="text-slate-400">Odds</p>
                    <p className="font-semibold text-blue-400">{opp.detected_odds.toFixed(2)}</p>
                  </div>
                  <div className="bg-slate-700/30 p-3 rounded">
                    <p className="text-slate-400">True Prob</p>
                    <p className="font-semibold text-white">{(opp.true_prob * 100).toFixed(1)}%</p>
                  </div>
                  <div className="bg-slate-700/30 p-3 rounded">
                    <p className="text-slate-400">Stake</p>
                    <p className="font-semibold text-white">${opp.recommended_stake?.toFixed(2) || 'N/A'}</p>
                  </div>
                  <div className="bg-slate-700/30 p-3 rounded">
                    <p className="text-slate-400">Confidence</p>
                    <p className="font-semibold text-white">{(opp.confidence * 100).toFixed(0)}%</p>
                  </div>
                </div>

                <div className="flex gap-3">
                  <button
                    onClick={() =>
                      handlePlaceBet(opp.id, opp.recommended_stake, opp.detected_odds)
                    }
                    className="flex-1 btn-primary font-semibold"
                  >
                    Place Bet
                  </button>
                  <button
                    onClick={() => handleDismiss(opp.id)}
                    className="btn-secondary font-semibold"
                  >
                    Dismiss
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
