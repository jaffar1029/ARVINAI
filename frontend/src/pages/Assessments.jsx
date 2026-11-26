import { useEffect, useState, useMemo } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { Brain, Clock, Award, ShieldCheck, Flame, ArrowLeft, Lock, PlayCircle, CheckCircle, XCircle, Sparkles, Zap, Target } from 'lucide-react'
import { useStore } from '../store/useStore'
import { GlassCard } from '../components/ui/GlassCard'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import SEO from '../components/SEO'
import QuizPanel from '../components/QuizPanel'

export default function Assessments() {
  const { assessments, fetchAssessments, generateAssessment, submitAssessment, unlockNextModule } = useStore()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const skillParam = searchParams.get('skill')
  const moduleId = searchParams.get('moduleId')

  const [selectedAssessment, setSelectedAssessment] = useState(null)
  const [loading, setLoading] = useState(true)
  const [quizMode, setQuizMode] = useState(false)

  useEffect(() => {
    const load = async () => {
      await fetchAssessments()
      setLoading(false)
    }
    load()
  }, [fetchAssessments])

  useEffect(() => {
    if (skillParam && assessments.length > 0) {
      const found = assessments.find(a => a.skill_name && a.skill_name.toLowerCase() === skillParam.toLowerCase())
      if (found) {
        setSelectedAssessment(found)
      } else {
        // If not found, maybe offer to generate one?
        // For now, just select the first one or nothing
      }
    } else if (assessments.length > 0 && !selectedAssessment) {
      setSelectedAssessment(assessments[0])
    }
  }, [skillParam, assessments])

  const handleStartQuiz = () => {
    setQuizMode(true)
  }

  const handleGenerate = async () => {
    if (!skillParam) return
    setLoading(true)
    try {
      const newAssessment = await generateAssessment(skillParam, 'Intermediate')
      setSelectedAssessment(newAssessment)
      // Refresh list
      await fetchAssessments()
    } catch (error) {
      console.error("Generation failed", error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  // Quiz View
  if (quizMode && selectedAssessment) {
    return (
      <div className="w-full max-w-6xl mx-auto py-10 space-y-6 relative z-10">
        <SEO title={`Assessment: ${selectedAssessment.title} | ARVIN.AI`} />
        
        <div className="flex items-center justify-between mb-4">
          <Button variant="ghost" onClick={() => setQuizMode(false)} className="text-muted-foreground hover:text-foreground">
            <ArrowLeft className="w-4 h-4 mr-2" /> Exit Assessment
          </Button>
        </div>

        <QuizPanel 
            skillName={selectedAssessment.skill_name} 
            assessment={selectedAssessment}
            moduleId={moduleId}
            onComplete={(passed) => {
                if (!passed) {
                    // Optional: handle failure specific logic if needed, 
                    // but QuizPanel handles retry UI.
                }
            }}
        />
      </div>
    )
  }

  // Dashboard View
  return (
    <div className="space-y-8 relative z-10 pb-20">
      <SEO title="Assessments | ARVIN.AI" />
      
      <div className="flex flex-col gap-4">
        <button 
          onClick={() => navigate('/dashboard')} 
          className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-2 transition-colors w-fit group"
        >
          <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
          Back to Dashboard
        </button>
        <div>
          <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
            Skill Assessments <Brain className="w-8 h-8 text-primary" />
          </h1>
          <p className="text-muted-foreground mt-1 text-lg">Validate your skills to unlock new milestones</p>
        </div>
      </div>

      {assessments.length === 0 && !loading ? (
        <GlassCard className="text-center py-20 border-dashed border-border">
          <div className="w-20 h-20 bg-secondary rounded-full flex items-center justify-center mx-auto mb-6 border border-border">
            <Brain className="w-10 h-10 text-muted-foreground" />
          </div>
          <h3 className="text-2xl font-bold text-foreground mb-2">No Assessments Available</h3>
          <p className="text-muted-foreground mb-8">Generate an assessment for a specific skill to get started.</p>
          {skillParam ? (
             <Button onClick={handleGenerate} variant="glow">
                <Sparkles className="w-4 h-4 mr-2" />
                Generate Assessment for "{skillParam}"
             </Button>
          ) : (
             <p className="text-sm text-muted-foreground">Go to your Learning Path to select a skill.</p>
          )}
        </GlassCard>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1 space-y-4">
            <h2 className="font-bold text-foreground px-1 flex items-center gap-2">
                <Target className="w-4 h-4 text-primary" />
                Available Challenges
            </h2>
            <div className="space-y-3 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
                {assessments.map((assessment) => (
                <button
                    key={assessment.id}
                    onClick={() => setSelectedAssessment(assessment)}
                    className={`w-full text-left p-4 rounded-xl border transition-all duration-300 group ${
                    selectedAssessment?.id === assessment.id 
                        ? 'border-primary bg-primary/10 shadow-[0_0_20px_rgba(var(--primary),0.2)]' 
                        : 'border-border bg-card/30 hover:bg-card/50 hover:border-border'
                    }`}
                >
                    <h3 className={`font-bold transition-colors ${selectedAssessment?.id === assessment.id ? 'text-primary' : 'text-muted-foreground group-hover:text-foreground'}`}>
                        {assessment.title}
                    </h3>
                    <div className="flex items-center gap-2 mt-2">
                        <Badge variant="secondary" className="text-[10px] py-0 h-5">{assessment.difficulty}</Badge>
                        <span className="text-xs text-muted-foreground">{assessment.questions.length} Qs</span>
                    </div>
                </button>
                ))}
            </div>
            
            {skillParam && !assessments.find(a => a.skill_name.toLowerCase() === skillParam.toLowerCase()) && (
               <GlassCard className="bg-primary/10 border-primary/20 p-4">
                 <p className="text-sm text-primary mb-3">No assessment found for <strong className="text-foreground">{skillParam}</strong>.</p>
                 <Button size="sm" onClick={handleGenerate} className="w-full" variant="glow">
                    <Sparkles className="w-3 h-3 mr-2" /> Generate Now
                 </Button>
               </GlassCard>
            )}
          </div>

          <div className="lg:col-span-2">
            {selectedAssessment && (
              <GlassCard className="h-full flex flex-col relative overflow-hidden p-5" hoverEffect>
                {/* Decorative Background */}
                <div className="absolute top-0 right-0 w-64 h-64 bg-primary/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>

                <div className="flex items-start justify-between mb-8 relative z-10">
                  <div>
                    <Badge variant="primary" className="mb-3 bg-primary/20 text-primary border-primary/30">{selectedAssessment.difficulty}</Badge>
                    <h2 className="text-4xl font-bold text-foreground mb-2">{selectedAssessment.title}</h2>
                    <p className="text-muted-foreground text-lg">Test your knowledge in <span className="text-primary">{selectedAssessment.skill_name}</span></p>
                  </div>
                  <div className="p-4 bg-card/50 rounded-2xl text-primary border border-border shadow-xl">
                    <Brain className="w-10 h-10" />
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4 mb-10 relative z-10">
                  <div className="p-6 bg-card/50 rounded-2xl text-center border border-border hover:bg-card/80 transition-colors">
                    <p className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Questions</p>
                    <p className="text-2xl font-bold text-foreground">{selectedAssessment.questions?.length || 0}</p>
                  </div>
                  <div className="p-6 bg-card/50 rounded-2xl text-center border border-border hover:bg-card/80 transition-colors">
                    <p className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Time</p>
                    <p className="text-2xl font-bold text-foreground">~15 min</p>
                  </div>
                  <div className="p-6 bg-card/50 rounded-2xl text-center border border-border hover:bg-card/80 transition-colors">
                    <p className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Passing</p>
                    <p className="text-2xl font-bold text-green-500">70%</p>
                  </div>
                </div>

                <div className="mt-auto relative z-10">
                  <Button size="lg" className="w-full text-lg h-14" onClick={handleStartQuiz} variant="glow">
                    <PlayCircle className="w-5 h-5 mr-2" />
                    Start Assessment
                  </Button>
                  <p className="text-xs text-center text-muted-foreground mt-4 flex items-center justify-center gap-2">
                    <ShieldCheck className="w-3 h-3" />
                    Results will be recorded to your learning profile.
                  </p>
                </div>
              </GlassCard>
            )}
          </div>
        </div>
      )}
    </div>
  )
}