import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Milestone, CheckCircle2, ArrowLeft, Target, Clock, Award, Lock, PlayCircle, Brain, Sparkles, Zap } from 'lucide-react'
import { useStore } from '../store/useStore'
import { GlassCard } from '../components/ui/GlassCard'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import SEO from '../components/SEO'

export default function LearningPath() {
  const { learningPath, fetchLearningPath, generateLearningPath, user } = useStore()
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const loadPath = async () => {
      await fetchLearningPath()
      setLoading(false)
    }
    loadPath()
  }, [fetchLearningPath])

  const handleGenerate = async () => {
    if (!user?.target_role) {
        // Ideally show a toast or modal, but redirecting to profile is fine for now
        navigate('/profile')
        return
    }
    setGenerating(true)
    try {
        await generateLearningPath(user.target_role)
    } catch (e) {
        console.error(e)
    } finally {
        setGenerating(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  if (!learningPath) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center relative overflow-hidden">
        {/* Background Effects */}
        <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10">
            <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary/20 rounded-full blur-3xl animate-blob"></div>
            <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-secondary/20 rounded-full blur-3xl animate-blob animation-delay-2000"></div>
        </div>

        <GlassCard className="text-center py-20 px-8 max-w-2xl mx-auto relative z-10">
          <div className="w-20 h-20 bg-card rounded-full flex items-center justify-center mx-auto mb-6 border border-border">
            <Target className="w-10 h-10 text-primary" />
          </div>
          <h2 className="text-3xl font-bold text-foreground mb-4">No Learning Path Found</h2>
          <p className="text-muted-foreground mb-8 text-lg">
            Generate a personalized path for <span className="font-semibold text-foreground">{user?.target_role || 'your target role'}</span> to get started.
          </p>
          <div className="flex gap-4 justify-center">
              <Button onClick={() => navigate('/dashboard')} variant="outline">Go to Dashboard</Button>
              <Button onClick={handleGenerate} isLoading={generating} disabled={!user?.target_role} variant="glow">
                  <Sparkles className="w-4 h-4 mr-2" />
                  {user?.target_role ? 'Generate Path Now' : 'Set Target Role'}
              </Button>
          </div>
        </GlassCard>
      </div>
    )
  }

  const milestones = learningPath.milestones || []
  const completion = Math.round(learningPath.overall_progress || 0)

  return (
    <div className="space-y-8 relative z-10 pb-20">
      <SEO title="Learning Path | ARVIN.AI" />
      
      {/* Header */}
      <div className="flex flex-col gap-4">
        <button 
          onClick={() => navigate('/dashboard')} 
          className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-2 transition-colors w-fit group"
        >
          <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
          Back to Dashboard
        </button>
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h1 className="text-4xl font-bold text-foreground mb-2 flex items-center gap-3">
              Your Learning Journey <Sparkles className="w-6 h-6 text-primary" />
            </h1>
            <p className="text-muted-foreground text-lg">Target Role: <span className="font-semibold text-primary">{learningPath.target_role}</span></p>
          </div>
          <Button onClick={handleGenerate} variant="outline" size="sm" isLoading={generating}>
            <Zap className="w-4 h-4 mr-2" /> Regenerate Path
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <GlassCard className="relative overflow-hidden group p-5" hoverEffect>
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <Target className="w-24 h-24 text-primary" />
          </div>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-primary/20 rounded-lg text-primary border border-primary/30">
              <Target className="w-5 h-5" />
            </div>
            <p className="text-sm text-muted-foreground">Completion</p>
          </div>
          <p className="text-4xl font-bold text-foreground">{completion}%</p>
          <div className="w-full bg-secondary/20 h-1 mt-4 rounded-full overflow-hidden">
            <div className="bg-primary h-full transition-all duration-1000" style={{ width: `${completion}%` }}></div>
          </div>
        </GlassCard>

        <GlassCard className="relative overflow-hidden group p-5" hoverEffect>
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <Award className="w-24 h-24 text-secondary" />
          </div>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-secondary/20 rounded-lg text-secondary border border-secondary/30">
              <Award className="w-5 h-5" />
            </div>
            <p className="text-sm text-muted-foreground">Milestones</p>
          </div>
          <p className="text-4xl font-bold text-foreground">{milestones.length}</p>
          <p className="text-xs text-muted-foreground mt-1">Steps to mastery</p>
        </GlassCard>

        <GlassCard className="relative overflow-hidden group p-5" hoverEffect>
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <Clock className="w-24 h-24 text-green-500" />
          </div>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-green-500/20 rounded-lg text-green-400 border border-green-500/30">
              <Clock className="w-5 h-5" />
            </div>
            <p className="text-sm text-muted-foreground">Est. Time</p>
          </div>
          <p className="text-4xl font-bold text-foreground">4 Weeks</p>
          <p className="text-xs text-muted-foreground mt-1">Based on pace</p>
        </GlassCard>
      </div>

      {/* Timeline */}
      <div className="space-y-12 relative before:absolute before:inset-0 before:ml-6 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-primary/50 before:via-border before:to-transparent">
        {milestones.map((milestone, idx) => {
          const isLocked = milestone.status === 'pending' && idx > 0 && milestones[idx - 1].status !== 'completed';
          const isActive = milestone.status === 'in_progress';
          const isCompleted = milestone.status === 'completed';

          return (
            <div key={idx} className={`relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group ${isLocked ? 'opacity-60 grayscale' : ''}`}>
              
              {/* Timeline Node */}
              <div className={`flex items-center justify-center w-12 h-12 rounded-full border-4 border-background bg-background shadow-[0_0_20px_rgba(0,0,0,0.5)] shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 z-10 transition-all duration-500 ${
                isActive ? 'scale-110 border-primary shadow-[0_0_30px_hsl(var(--primary)/0.4)]' : 
                isCompleted ? 'border-green-500' : 'border-border'
              }`}>
                {isCompleted ? (
                  <CheckCircle2 className="w-6 h-6 text-green-400" />
                ) : isLocked ? (
                  <Lock className="w-5 h-5 text-muted-foreground" />
                ) : (
                  <span className="text-sm font-bold text-primary">{idx + 1}</span>
                )}
              </div>
              
              {/* Content Card */}
              <GlassCard 
                className={`w-[calc(100%-4rem)] md:w-[calc(50%-3rem)] p-5 transition-all duration-500 ${
                  isActive ? 'border-primary/50 bg-primary/5 translate-x-2 md:translate-x-0' : ''
                }`}
                hoverEffect={!isLocked}
              >
                <div className="flex items-center justify-between mb-4">
                  <Badge variant={isActive ? 'primary' : isCompleted ? 'success' : 'secondary'} className={isActive ? 'animate-pulse' : ''}>
                    {isActive ? 'In Progress' : isCompleted ? 'Completed' : 'Locked'}
                  </Badge>
                  <span className="text-xs text-muted-foreground font-mono uppercase tracking-wider">Step {idx + 1}</span>
                </div>
                
                <h3 className="text-xl font-bold text-foreground mb-2">{milestone.title}</h3>
                <p className="text-sm text-muted-foreground mb-6 leading-relaxed">{milestone.description}</p>

                <div className="space-y-3">
                  {/* Resources Link */}
                  <Button 
                    variant={isActive ? 'glow' : 'outline'} 
                    className="w-full justify-start group/btn" 
                    disabled={isLocked}
                    onClick={() => navigate('/my-learning')}
                  >
                    <PlayCircle className={`w-4 h-4 mr-2 ${isActive ? 'text-primary-foreground' : 'text-primary group-hover/btn:text-primary'}`} />
                    Start Learning Module
                  </Button>

                  {/* Assessment Link */}
                  <div className="mt-4 pt-4 border-t border-border">
                    <p className="text-xs font-semibold text-muted-foreground mb-3 uppercase tracking-wider flex items-center gap-2">
                      <Lock className="w-3 h-3" /> Required to Unlock Next Week
                    </p>
                    <Button 
                      variant={isCompleted ? 'outline' : 'secondary'} 
                      className={`w-full justify-start relative overflow-hidden ${isCompleted ? 'border-green-500/30 text-green-400 hover:bg-green-500/10' : ''}`}
                      disabled={isLocked || !milestone.skill_name}
                      onClick={() => {
                        if (milestone.skill_name) {
                          navigate(`/assessments?skill=${encodeURIComponent(milestone.skill_name)}`)
                        }
                      }}
                    >
                      <Brain className="w-4 h-4 mr-2" />
                      {isCompleted ? 'Assessment Passed ✅' : 'Take Weekly Assessment'}
                    </Button>
                  </div>
                </div>
              </GlassCard>
            </div>
          )
        })}
      </div>
    </div>
  )
}
