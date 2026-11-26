import { useState, useEffect } from 'react'
import { CheckCircle, Award, Flame, AlertCircle } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { dracula } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { Button } from './ui/Button'
import { GlassCard } from './ui/GlassCard'
import { useStore } from '../store/useStore'
import { cn } from '../lib/utils'

export default function QuizPanel({ skillName, moduleId, onComplete, assessment: initialAssessment }) {
  const { assessments, fetchAssessments, generateAssessment, submitAssessment, unlockNextModule } = useStore()

  const [ assessment, setAssessment ] = useState(initialAssessment || null)
  const [ loading, setLoading ] = useState(!initialAssessment)
  const [ currentQuestionIndex, setCurrentQuestionIndex ] = useState(0)
  const [ answers, setAnswers ] = useState({})
  const [ submitting, setSubmitting ] = useState(false)
  const [ result, setResult ] = useState(null)

  useEffect(() => {
    if (initialAssessment) {
      setAssessment(initialAssessment)
      setLoading(false)
      return
    }

    const load = async () => {
      setLoading(true)
      try {
        if (!skillName) {
          console.warn("QuizPanel: skillName is missing")
          setLoading(false)
          return
        }

        // 1. Try to find existing assessment for this module/skill
        let found = assessments.find(a =>
          a.skill_name.toLowerCase().includes(skillName.toLowerCase()) ||
          (a.skill_name.includes(`Week`) && a.skill_name.includes(skillName))
        )

        if (!found) {
          // Fetch fresh list
          const freshList = await fetchAssessments()
          if (freshList) {
            found = freshList.find(a =>
              a.skill_name.toLowerCase().includes(skillName.toLowerCase())
            )
          }
        }

        if (found && found.questions && found.questions.length > 0) {
          setAssessment(found)
        } else {
          // Generate one if missing OR if found but empty
          const newAssessment = await generateAssessment(skillName, 'Intermediate')
          setAssessment(newAssessment)
        }
      } catch (e) {
        console.error("Failed to load/generate quiz", e)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [ skillName, assessments, fetchAssessments, generateAssessment, initialAssessment ])

  const handleAnswer = (optionIndex) => {
    setAnswers(prev => ({
      ...prev,
      [ currentQuestionIndex ]: optionIndex
    }))
  }

  const handleNext = () => {
    if (currentQuestionIndex < assessment.questions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1)
    } else {
      handleSubmit()
    }
  }

  const handleSubmit = async () => {
    setSubmitting(true)
    try {
      const formattedAnswers = Object.entries(answers).map(([ qIdx, optIdx ]) => {
        const question = assessment.questions[ parseInt(qIdx) ]
        const optionId = [ "A", "B", "C", "D" ][ optIdx ]
        return {
          question_id: question.question_id || `q${parseInt(qIdx) + 1}`,
          selected_option_id: optionId
        }
      })

      const res = await submitAssessment(assessment.id, formattedAnswers)
      setResult(res)

      if (res.passed && moduleId) {
        await unlockNextModule(moduleId)
        if (onComplete) onComplete(true)
      }
    } catch (error) {
      console.error("Submission failed", error)
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mb-4"></div>
        <p className="text-gray-400">Generating assessment...</p>
      </div>
    )
  }

  if (!assessment) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <div className="w-16 h-16 bg-destructive/10 rounded-full flex items-center justify-center mb-4">
          <AlertCircle className="w-8 h-8 text-destructive" />
        </div>
        <h3 className="text-xl font-bold text-foreground mb-2">Failed to load assessment</h3>
        <p className="text-muted-foreground">Please try again later.</p>
      </div>
    )
  }

  if (result) {
    return (
      <div className="text-center py-10 space-y-6 animate-fade-in-up">
        <div className="mb-6 flex justify-center">
          { result.passed ? (
            <div className="p-6 bg-green-500/20 rounded-full text-green-500 border border-green-500/30 shadow-[0_0_30px_rgba(34,197,94,0.3)]">
              <Award className="w-16 h-16" />
            </div>
          ) : (
            <div className="p-6 bg-destructive/20 rounded-full text-destructive border border-destructive/30 shadow-[0_0_30px_rgba(239,68,68,0.3)]">
              <Flame className="w-16 h-16" />
            </div>
          ) }
        </div>

        <div>
          <h2 className="text-3xl font-bold text-foreground mb-2">
            { result.passed ? 'Module Unlocked!' : 'Keep Practicing' }
          </h2>
          <p className="text-muted-foreground">
            You scored <span className={ result.passed ? "text-green-500 font-bold" : "text-destructive font-bold" }>{ Math.round(result.score) }%</span>
          </p>
        </div>

        <div className="text-left space-y-4 max-h-[60vh] overflow-y-auto pr-2 custom-scrollbar">
          { result.question_results && result.question_results.map((qResult, idx) => (
            <div key={ idx } className="p-4 rounded-lg bg-secondary/10 border border-border">
              <div className="font-medium mb-2">
                <span className="text-muted-foreground mr-2">{ idx + 1 }.</span>
                <div className="inline-block prose prose-invert max-w-none prose-p:inline">
                  <div className="inline-block prose prose-invert max-w-none prose-p:inline">
                    <ReactMarkdown
                      components={ {
                        code({ node, inline, className, children, ...props }) {
                          const match = /language-(\w+)/.exec(className || '')
                          return !inline && match ? (
                            <SyntaxHighlighter
                              style={ dracula }
                              language={ match[ 1 ] }
                              PreTag="div"
                              { ...props }
                            >
                              { String(children).replace(/\n$/, '') }
                            </SyntaxHighlighter>
                          ) : (
                            <code className={ className } { ...props }>
                              { children }
                            </code>
                          )
                        }
                      } }
                    >
                      { qResult.question_text }
                    </ReactMarkdown>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm mb-3">
                <div className={ cn("p-3 rounded border", qResult.is_correct ? "bg-green-500/10 border-green-500/30" : "bg-destructive/10 border-destructive/30") }>
                  <span className="font-bold block mb-1">Your Answer:</span>
                  { qResult.selected_option || "Skipped" }
                </div>
                <div className="p-3 rounded border bg-primary/10 border-primary/30">
                  <span className="font-bold block mb-1">Correct Answer:</span>
                  { qResult.correct_option }
                </div>
              </div>

              { qResult.explanation && (
                <div className="text-sm text-muted-foreground bg-secondary/30 p-3 rounded">
                  <span className="font-bold text-foreground">Explanation: </span>
                  { qResult.explanation }
                </div>
              ) }
            </div>
          )) }
        </div>

        <div className="flex justify-center gap-4 pt-4">
          { result.passed ? (
            <Button onClick={ () => onComplete && onComplete(true) } variant="glow" size="lg">
              Continue to Next Module
            </Button>
          ) : (
            <Button variant="outline" onClick={ () => { setResult(null); setCurrentQuestionIndex(0); setAnswers({}); } }>
              Try Again
            </Button>
          ) }
        </div>
      </div>
    )
  }

  const question = assessment?.questions?.[ currentQuestionIndex ]

  if (!question) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <AlertCircle className="w-12 h-12 text-destructive mb-4" />
        <h3 className="text-xl font-bold text-foreground mb-2">Assessment Error</h3>
        <p className="text-muted-foreground mb-4">This assessment seems to be empty or invalid.</p>
        <Button variant="outline" onClick={ () => window.location.reload() }>Reload Page</Button>
      </div>
    )
  }

  const progress = ((currentQuestionIndex + 1) / assessment.questions.length) * 100

  return (
    <div className="w-full mx-auto py-6 space-y-8">
      <div className="space-y-2">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground font-mono">
            Question { currentQuestionIndex + 1 } <span className="text-muted-foreground/60">/ { assessment.questions.length }</span>
          </span>
          <span className="text-primary font-bold">{ Math.round(progress) }%</span>
        </div>

        <div className="w-full bg-secondary/20 h-2 rounded-full overflow-hidden border border-border">
          <div
            className="bg-gradient-to-r from-primary to-secondary h-full transition-all duration-500 ease-out relative"
            style={ { width: `${progress}%` } }
          >
            <div className="absolute inset-0 bg-white/20 w-full h-full animate-[shimmer_2s_infinite] skew-x-12"></div>
          </div>
        </div>
      </div>

      <GlassCard className="p-8 md:p-10 relative overflow-hidden">
        {/* Decorative background elements */ }
        <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>

        <div className="text-lg md:text-xl font-bold text-foreground mb-8 leading-relaxed relative z-10 prose prose-invert max-w-none">
          <ReactMarkdown
            components={ {
              code({ node, inline, className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || '')
                return !inline && match ? (
                  <SyntaxHighlighter
                    style={ dracula }
                    language={ match[ 1 ] }
                    PreTag="div"
                    { ...props }
                  >
                    { String(children).replace(/\n$/, '') }
                  </SyntaxHighlighter>
                ) : (
                  <code className={ className } { ...props }>
                    { children }
                  </code>
                )
              }
            } }
          >
            { question.question_text || question.text }
          </ReactMarkdown>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 relative z-10">
          { question.options.map((option, idx) => (
            <button
              key={ idx }
              onClick={ () => handleAnswer(idx) }
              className={ cn(
                "w-full text-left p-4 rounded-xl border transition-all duration-200 group relative overflow-hidden h-full flex items-center",
                answers[ currentQuestionIndex ] === idx
                  ? "border-primary bg-primary/10 ring-1 ring-primary/50"
                  : "border-border bg-secondary/20 hover:bg-secondary/30 hover:border-primary/50"
              ) }
            >
              <div className="flex items-center gap-4 relative z-10 w-full">
                <div className={ cn(
                  "w-8 h-8 rounded-full border flex items-center justify-center transition-colors flex-shrink-0",
                  answers[ currentQuestionIndex ] === idx
                    ? "border-primary bg-primary text-primary-foreground shadow-lg shadow-primary/30"
                    : "border-border text-muted-foreground group-hover:border-primary/50 group-hover:text-foreground"
                ) }>
                  { answers[ currentQuestionIndex ] === idx ? (
                    <CheckCircle className="w-4 h-4" />
                  ) : (
                    <span className="text-sm font-bold">{ String.fromCharCode(65 + idx) }</span>
                  ) }
                </div>
                <span className={ cn(
                  "text-base md:text-lg transition-colors",
                  answers[ currentQuestionIndex ] === idx ? "text-foreground font-medium" : "text-muted-foreground group-hover:text-foreground"
                ) }>
                  { option.text || option }
                </span>
              </div>
            </button>
          )) }
        </div>

        <div className="mt-10 flex justify-end relative z-10">
          <Button
            onClick={ handleNext }
            disabled={ answers[ currentQuestionIndex ] === undefined || submitting }
            isLoading={ submitting }
            variant="gradient"
            size="lg"
            className="min-w-[140px]"
          >
            { currentQuestionIndex === assessment.questions.length - 1 ? 'Submit Quiz' : 'Next Question' }
          </Button>
        </div>
      </GlassCard>
    </div>
  )
}
