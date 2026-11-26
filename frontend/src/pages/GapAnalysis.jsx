import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  Target, ArrowRight, CheckCircle, AlertTriangle, 
  TrendingUp, Briefcase, Search, Sparkles, Zap, ArrowLeft
} from 'lucide-react'
import { GlassCard } from '../components/ui/GlassCard'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import SEO from '../components/SEO'
import api from '../api/axios'
import { useStore } from '../store/useStore'

export default function GapAnalysis() {
  const navigate = useNavigate()
  const { user, generateLearningPath } = useStore()
  const [targetRole, setTargetRole] = useState(user?.target_role || '')
  const [loading, setLoading] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const [suggestedRoles, setSuggestedRoles] = useState([])

  useEffect(() => {
    // Fetch suggested roles
    api.get('/gap-analysis/roles')
      .then(res => setSuggestedRoles(res.data))
      .catch(err => console.error(err))
  }, [])

  const handleAnalyze = async () => {
    if (!targetRole) return
    setLoading(true)
    try {
      const res = await api.post('/gap-analysis/analyze', { target_role: targetRole })
      setAnalysis(res.data)
    } catch (error) {
      console.error("Analysis failed", error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen pb-20 relative z-10">
      <SEO title="Skill Gap Analysis | ARVIN.AI" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col gap-4 mb-8">
          <button 
            onClick={() => navigate('/dashboard')} 
            className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-2 transition-colors w-fit group"
          >
            <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
            Back to Dashboard
          </button>
          <div>
            <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
              <Target className="w-8 h-8 text-primary" />
              Skill Gap Analysis
            </h1>
            <p className="text-muted-foreground mt-2 text-lg">
              Compare your current skills against your dream job role to identify what's missing.
            </p>
          </div>
        </div>

        {/* Input Section */}
        <GlassCard className="mb-8 p-8 relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
          
          <div className="flex flex-col md:flex-row gap-4 items-end relative z-10">
            <div className="flex-1 w-full">
              <label className="block text-sm font-medium text-muted-foreground mb-2">
                Target Job Role
              </label>
              <div className="relative group">
                <Briefcase className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground group-focus-within:text-primary transition-colors" />
                <input
                  type="text"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  placeholder="e.g. Senior Python Developer"
                  className="w-full pl-12 pr-4 py-4 rounded-xl border border-border bg-background/50 text-foreground placeholder-muted-foreground focus:ring-2 focus:ring-primary/50 focus:border-primary/50 outline-none transition-all backdrop-blur-sm"
                  list="roles-list"
                />
                <datalist id="roles-list">
                  {suggestedRoles.map((role, idx) => (
                    <option key={idx} value={role} />
                  ))}
                </datalist>
              </div>
            </div>
            <Button 
              onClick={handleAnalyze} 
              disabled={loading || !targetRole}
              className="w-full md:w-auto h-[58px] px-8"
              variant="glow"
              isLoading={loading}
            >
              {loading ? 'Analyzing...' : 'Analyze Gaps'}
              {!loading && <ArrowRight className="w-4 h-4 ml-2" />}
            </Button>
          </div>
        </GlassCard>

        {/* Results Section */}
        {analysis && (
          <div className="space-y-6 animate-in fade-in slide-in-from-bottom-8 duration-700">
            {/* Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <GlassCard className="relative overflow-hidden group p-6" hoverEffect>
                <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                  <Target className="w-24 h-24 text-primary" />
                </div>
                <p className="text-sm text-muted-foreground">Match Score</p>
                <div className="flex items-end gap-2 mt-1">
                  <span className="text-5xl font-bold text-foreground">{analysis.match_percentage}%</span>
                </div>
                <div className="w-full bg-secondary/20 rounded-full h-2 mt-4 overflow-hidden">
                  <div 
                    className="h-full rounded-full bg-gradient-to-r from-primary to-secondary transition-all duration-1000 ease-out" 
                    style={{ width: `${analysis.match_percentage}%` }} 
                  />
                </div>
              </GlassCard>
              
              <GlassCard className="relative overflow-hidden group border-l-4 border-l-red-500 p-6" hoverEffect>
                <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                  <AlertTriangle className="w-24 h-24 text-red-500" />
                </div>
                <p className="text-sm text-muted-foreground">Missing Skills</p>
                <p className="text-4xl font-bold text-foreground mt-1">{analysis.missing_skills.length}</p>
                <p className="text-xs text-red-500 mt-2 flex items-center gap-1">
                  <AlertTriangle className="w-3 h-3" /> Critical skills to acquire
                </p>
              </GlassCard>

              <GlassCard className="relative overflow-hidden group border-l-4 border-l-green-500 p-6" hoverEffect>
                <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                  <CheckCircle className="w-24 h-24 text-green-500" />
                </div>
                <p className="text-sm text-muted-foreground">Your Strengths</p>
                <p className="text-4xl font-bold text-foreground mt-1">{analysis.strengths.length}</p>
                <p className="text-xs text-green-500 mt-2 flex items-center gap-1">
                  <CheckCircle className="w-3 h-3" /> Skills that match the role
                </p>
              </GlassCard>
            </div>

            {/* Detailed Gaps */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <GlassCard className="p-6">
                <h3 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-red-500" />
                  Skill Gaps & Recommendations
                </h3>
                <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
                  {analysis.gaps.map((gap, idx) => (
                    <div key={idx} className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 hover:bg-red-500/20 transition-colors">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="font-bold text-foreground">{gap.skill_name}</h3>
                        <Badge variant="outline" className="border-red-500/30 text-red-500 bg-red-500/10">{gap.priority} Priority</Badge>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-muted-foreground mb-3">
                        <span className="bg-background/50 px-2 py-0.5 rounded">Current: <span className="font-semibold text-foreground">{gap.current_level}</span></span>
                        <ArrowRight className="w-4 h-4 text-muted-foreground" />
                        <span className="bg-background/50 px-2 py-0.5 rounded">Target: <span className="font-semibold text-foreground">{gap.target_level}</span></span>
                      </div>
                      <p className="text-sm text-muted-foreground leading-relaxed">{gap.gap_description}</p>
                    </div>
                  ))}
                  {analysis.missing_skills.map((skill, idx) => (
                    <div key={`missing-${idx}`} className="p-4 rounded-xl bg-card border border-border hover:bg-secondary/20 transition-colors">
                      <div className="flex items-center gap-3">
                        <div className="p-2 bg-orange-500/20 rounded-lg text-orange-500">
                          <AlertTriangle className="w-4 h-4" />
                        </div>
                        <div>
                          <h3 className="font-bold text-foreground">{skill}</h3>
                          <p className="text-xs text-muted-foreground">Missing completely from your profile</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </GlassCard>

              <GlassCard className="p-6 flex flex-col">
                <h3 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
                  <CheckCircle className="w-5 h-5 text-green-500" />
                  Your Strengths
                </h3>
                <div className="space-y-3 flex-1">
                  {analysis.strengths.map((strength, idx) => (
                    <div key={idx} className="flex items-center gap-3 p-3 rounded-xl bg-green-500/10 border border-green-500/20 text-green-600 dark:text-green-400">
                      <CheckCircle className="w-5 h-5 text-green-500" />
                      <span className="font-medium">{strength}</span>
                    </div>
                  ))}
                  
                  <div className="mt-8 p-6 bg-blue-500/10 border border-blue-500/20 rounded-xl relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/20 rounded-full blur-2xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
                    <h4 className="font-bold text-blue-600 dark:text-blue-300 mb-3 flex items-center gap-2 relative z-10">
                      <Sparkles className="w-4 h-4" /> AI Summary
                    </h4>
                    <p className="text-sm text-blue-700 dark:text-blue-200 leading-relaxed relative z-10">
                      {analysis.summary}
                    </p>
                  </div>
                </div>

                <div className="mt-6 pt-6 border-t border-border">
                  <Button 
                    className="w-full" 
                    size="lg"
                    variant="gradient"
                    disabled={generating}
                    isLoading={generating}
                    onClick={async () => {
                        setGenerating(true)
                        try {
                            await generateLearningPath(targetRole, analysis.missing_skills, true)
                            navigate('/learning-path')
                        } catch (e) {
                            console.error("Failed to generate path", e)
                        } finally {
                            setGenerating(false)
                        }
                    }}
                  >
                    <Zap className="w-4 h-4 mr-2" />
                    {generating ? 'Generating Path...' : 'Generate Learning Path for this Role'}
                  </Button>
                </div>
              </GlassCard>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
