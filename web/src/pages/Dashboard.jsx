import { useEffect, useState } from 'react'
import { TrendingUp, DollarSign, Target, AlertCircle } from 'lucide-react'
import { endpoints } from '../services/api'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [opportunities, setOpportunities] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [roiRes, oppRes] = await Promise.all([
          endpoints.analytics.roi(),
          endpoints.opportunities.list(),
        ])
        setStats(roiRes.data)
        setOpportunities(oppRes.data.slice(0, 5))
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [])

  if (loading) {
    return <div className="text-center py-12">Loading dashboard...</div>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Dashboard</h1>
        <p className="text-slate-400">Overview of your betting performance</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="stat-box">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">ROI</p>
              <p className="text-3xl font-bold text-white mt-2">
                {stats?.roi_percent?.toFixed(1)}%
              </p>
            </div>
            <TrendingUp className="text-green-500" size={32} />
          </div>
        </div>

        <div className="stat-box">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Total Profit/Loss</p>
              <p className={`text-3xl font-bold mt-2 ${
                stats?.total_profit_loss >= 0 ? 'text-green-400' : 'text-red-400'
              }`}>
                ${stats?.total_profit_loss?.toFixed(2)}
              </p>
            </div>
            <DollarSign className="text-blue-500" size={32} />
          </div>
        </div>

        <div className="stat-box">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Settled Bets</p>
              <p className="text-3xl font-bold text-white mt-2">
                {stats?.settled_bets}
              </p>
            </div>
            <Target className="text-purple-500" size={32} />
          </div>
        </div>

        <div className="stat-box">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Avg Stake</p>
              <p className="text-3xl font-bold text-white mt-2">
                ${stats?.avg_stake?.toFixed(2)}
              </p>
            </div>
            <AlertCircle className="text-yellow-500" size={32} />
          </div>
        </div>
      </div>

      {/* Recent Opportunities */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">Recent Opportunities</h2>
        <div className="space-y-3">
          {opportunities.length === 0 ? (
            <p className="text-slate-400 py-8 text-center">No active opportunities</p>
          ) : (
            opportunities.map((opp) => (
              <div key={opp.id} className="flex items-center justify-between p-4 bg-slate-700/50 rounded-lg hover:bg-slate-700 transition">
                <div className="flex-1">
                  <p className="font-semibold text-white">{opp.market} - {opp.selection}</p>
                  <p className="text-sm text-slate-400">Edge: {(opp.edge * 100).toFixed(2)}%</p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-green-400">{opp.detected_odds.toFixed(2)}</p>
                  <p className="text-sm text-slate-400">True Prob: {(opp.true_prob * 100).toFixed(1)}%</p>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
