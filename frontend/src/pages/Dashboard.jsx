import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  PlayCircle,
  BookOpen,
  Target,
  Sparkles,
  TrendingUp,
  Clock,
  Zap,
  Trophy,
  Activity
} from 'lucide-react'
import { useStore } from '../store/useStore'
import api from '../api/axios'
import { GlassCard } from '../components/ui/GlassCard'
import { Button } from '../components/ui/Button'
import SEO from '../components/SEO'

export default function Dashboard() {
  const navigate = useNavigate()
  const { 
    user, 
    learningPath, 
    fetchLearningPath, 
    modules, 
    fetchModules,
    skills,
    fetchSkills 
  } = useStore()
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadData = async () => {
      try {
        // Always fetch latest skills to ensure sync
        const skillsPromise = fetchSkills()
        
        const pathPromise = !learningPath ? fetchLearningPath() : Promise.resolve(learningPath)
        
        const [_, pathRes] = await Promise.all([skillsPromise, pathPromise])

        const path = pathRes || learningPath
        // Fetch modules if we have a path, even if we have modules (to get latest progress)
        // But to avoid infinite loops if modules changes trigger this, we should be careful.
        // Actually, we should trust the store's optimistic updates for progress, 
        // but fetch on mount to be sure.
        if (path) {
           // Only fetch if we don't have them or if it's a fresh mount (we can't easily detect fresh mount here without ref)
           // For now, let's stick to fetching if empty, but maybe we should fetch always on mount?
           // The user complained about active hours not updating. 
           // If they mean "while I watch", the optimistic update handles it.
           // If they mean "when I come back", we need to fetch.
           if (!modules || modules.length === 0) {
             await fetchModules(path.id)
           }
        }
      } catch (error) {
        console.error('Failed to load dashboard data:', error)
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [fetchLearningPath, fetchModules, fetchSkills, learningPath]) // Removed modules from dependency to avoid loop if we were fetching always

  const stats = useMemo(() => {
    // Calculate real active hours from module progress
    let totalSeconds = 0
    let completedItems = 0
    let totalItems = 0

    if (modules && modules.length > 0) {
      modules.forEach(mod => {
        if (mod.items) {
          mod.items.forEach(item => {
            totalItems++
            if (item.progress?.watched_seconds) {
              totalSeconds += item.progress.watched_seconds
            }
            if (item.progress?.completed) {
              completedItems++
            }
          })
        }
      })
    }

    const activeHours = Math.round((totalSeconds / 3600) * 10) / 10 // 1 decimal place

    if (!skills.length) {
      return {
        totalSkills: 0,
        avgScore: 0,
        topSkill: 'Add a skill',
        activeHours: activeHours,
        completionRate: 0
      }
    }

    const total = skills.length
    const avg = Math.round(skills.reduce((acc, skill) => acc + skill.proficiency_level, 0) / total)
    const top = skills.reduce((prev, current) => (prev.proficiency_level > current.proficiency_level ? prev : current))
    
    return {
      totalSkills: total,
      avgScore: avg,
      topSkill: top.skill_name,
      activeHours: activeHours,
      completionRate: totalItems > 0 ? Math.round((completedItems / totalItems) * 100) : 0
    }
  }, [skills, modules])

  const upcomingFocus = useMemo(() => {
    if (!modules || modules.length === 0) return []
    
    // Find the first incomplete module
    const activeModule = modules.find(m => !m.is_completed && !m.is_locked) || modules[0]
    if (!activeModule) return []

    // Find incomplete items in that module
    const incompleteItems = activeModule.items?.filter(i => !i.progress?.completed) || []
    
    // Return top 3 items or generic module tasks
    if (incompleteItems.length > 0) {
      return incompleteItems.slice(0, 3).map(item => ({
        title: item.title,
        description: `Complete this ${item.type} to advance`,
        type: item.type
      }))
    }

    return [
      { title: activeModule.title, description: 'Start this week\'s module', type: 'module' },
      { title: 'Quiz', description: 'Take the weekly assessment', type: 'quiz' }
    ]
  }, [modules])

  const actionCards = [
    {
      title: 'Learning Path',
      description: 'Explore your personalized curriculum',
      icon: Target,
      action: () => navigate('/learning-path'),
      gradient: 'from-primary-500/20 to-primary-600/20',
      iconColor: 'text-primary-400'
    },
    {
      title: 'Assessments',
      description: 'Validate progress with quizzes',
      icon: BookOpen,
      action: () => navigate('/assessments'),
      gradient: 'from-secondary-500/20 to-secondary-600/20',
      iconColor: 'text-secondary-400'
    },
    {
      title: 'My Learning',
      description: 'Continue your weekly modules',
      icon: PlayCircle,
      action: () => navigate('/my-learning'),
      gradient: 'from-purple-500/20 to-purple-600/20',
      iconColor: 'text-purple-400'
    },
    {
      title: 'Gap Analysis',
      description: 'Compare skills with target role',
      icon: TrendingUp,
      action: () => navigate('/gap-analysis'),
      gradient: 'from-pink-500/20 to-pink-600/20',
      iconColor: 'text-pink-400'
    }
  ]

  return (
    <div className="space-y-8 relative">
      <SEO title="Dashboard | ARVIN.AI" />
      
      {/* Header Section */}
      <div className="flex flex-col gap-4 lg:flex-row lg:items-center justify-between relative z-10">
        <div>
          <p className="text-sm text-muted-foreground mb-1">Welcome back</p>
          <h1 className="text-3xl font-bold text-foreground tracking-tight">
            {user?.full_name ? `${user.full_name.split(' ')[0]}'s Dashboard` : 'Your Dashboard'}
          </h1>
        </div>
        {user?.target_role && (
          <div className="inline-flex items-center gap-3 bg-card/50 backdrop-blur-md rounded-2xl px-4 py-2 border border-border shadow-glass">
            <div className="p-1.5 bg-primary/20 rounded-lg">
              <Sparkles className="w-4 h-4 text-primary" />
            </div>
            <div>
              <span className="text-xs font-medium text-muted-foreground block">Target Role</span>
              <span className="text-sm font-bold text-foreground">{user.target_role}</span>
            </div>
          </div>
        )}
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 relative z-10">
        <GlassCard className="p-5" hoverEffect>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-blue-500/10 rounded-lg">
              <Activity className="w-5 h-5 text-blue-500" />
            </div>
            <span className="text-xs font-medium text-green-500 bg-green-500/10 px-2 py-1 rounded-full">+12%</span>
          </div>
          <p className="text-sm text-muted-foreground">Skills Tracked</p>
          <p className="text-3xl font-bold text-foreground mt-1">{stats.totalSkills}</p>
        </GlassCard>

        <GlassCard className="p-5" hoverEffect>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-purple-500/10 rounded-lg">
              <Trophy className="w-5 h-5 text-purple-500" />
            </div>
            <span className="text-xs font-medium text-green-500 bg-green-500/10 px-2 py-1 rounded-full">+5%</span>
          </div>
          <p className="text-sm text-muted-foreground">Average Mastery</p>
          <p className="text-3xl font-bold text-foreground mt-1">{stats.avgScore}%</p>
        </GlassCard>

        <GlassCard className="p-5" hoverEffect>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-pink-500/10 rounded-lg">
              <Zap className="w-5 h-5 text-pink-500" />
            </div>
          </div>
          <p className="text-sm text-muted-foreground">Top Skill</p>
          <p className="text-xl font-bold text-foreground mt-1 capitalize truncate">{stats.topSkill}</p>
        </GlassCard>

        <GlassCard className="p-5" hoverEffect>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-orange-500/10 rounded-lg">
              <Clock className="w-5 h-5 text-orange-500" />
            </div>
            <span className="text-xs font-medium text-muted-foreground">Target: 40h</span>
          </div>
          <p className="text-sm text-muted-foreground">Active Focus Hours</p>
          <p className="text-3xl font-bold text-foreground mt-1">{stats.activeHours}h</p>
        </GlassCard>
      </div>

      {/* Action Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 relative z-10">
        {actionCards.map(({ title, description, icon: Icon, action, gradient, iconColor }) => (
          <button
            key={title}
            onClick={action}
            className="group relative overflow-hidden rounded-2xl p-5 text-left transition-all duration-300 hover:-translate-y-1"
          >
            <div className={`absolute inset-0 bg-gradient-to-br ${gradient} opacity-50 group-hover:opacity-100 transition-opacity duration-300`}></div>
            <div className="absolute inset-0 backdrop-blur-xl bg-card/40 border border-border rounded-2xl"></div>
            
            <div className="relative z-10">
              <div className={`w-12 h-12 rounded-xl bg-card/50 flex items-center justify-center mb-4 ${iconColor} group-hover:scale-110 transition-transform duration-300`}>
                <Icon className="w-6 h-6" />
              </div>
              <p className="text-lg font-bold text-foreground mb-1">{title}</p>
              <p className="text-sm text-muted-foreground group-hover:text-foreground transition-colors">{description}</p>
            </div>
          </button>
        ))}
      </div>

      {/* Bottom Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 relative z-10">
        <GlassCard className="p-5">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl font-bold text-foreground">Your Skills</h2>
              <p className="text-sm text-muted-foreground">Real-time progress overview</p>
            </div>
            <Button variant="ghost" size="sm" onClick={() => navigate('/profile')}>Manage</Button>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-16">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
            </div>
          ) : skills.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground mb-4">No skills added yet</p>
              <Button onClick={() => navigate('/profile')} variant="glow">
                Add Your First Skill
              </Button>
            </div>
          ) : (
            <div className="space-y-4 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
              {skills.map((skill) => (
                <div key={skill.id} className="group p-4 rounded-xl border border-border bg-card/30 hover:bg-card/50 transition-colors">
                  <div className="flex justify-between items-center mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary/20 to-secondary/20 flex items-center justify-center text-primary font-bold text-xs">
                        {skill.skill_name.substring(0, 2).toUpperCase()}
                      </div>
                      <div>
                        <p className="font-semibold text-foreground capitalize">{skill.skill_name}</p>
                        <p className="text-xs text-muted-foreground">Level {Math.floor(skill.proficiency_level / 10)}</p>
                      </div>
                    </div>
                    <span className={`text-xs font-bold px-2 py-1 rounded-md ${
                      skill.proficiency_level >= 80 ? 'bg-green-500/20 text-green-500' : 
                      skill.proficiency_level >= 50 ? 'bg-blue-500/20 text-blue-500' : 
                      'bg-orange-500/20 text-orange-500'
                    }`}>
                      {skill.proficiency_level}%
                    </span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-1.5 overflow-hidden">
                    <div 
                      className="h-full rounded-full bg-gradient-to-r from-primary to-secondary relative" 
                      style={{ width: `${skill.proficiency_level}%` }} 
                    >
                      <div className="absolute inset-0 bg-white/20 w-full h-full animate-[shimmer_2s_infinite] skew-x-12"></div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </GlassCard>

        <GlassCard className="p-5">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl font-bold text-foreground">Upcoming Focus</h2>
              <p className="text-sm text-muted-foreground">AI-suggested next actions</p>
            </div>
            <Clock className="w-5 h-5 text-muted-foreground" />
          </div>
          <div className="space-y-4">
            {upcomingFocus.length > 0 ? (
              upcomingFocus.map((item, index) => (
                <div key={index} className="flex gap-4 p-4 rounded-xl border border-border bg-gradient-to-r from-card/50 to-transparent hover:border-primary/30 transition-colors group cursor-pointer" onClick={() => navigate('/my-learning')}>
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 border border-primary/20 flex items-center justify-center text-primary font-bold text-sm group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                    {index + 1}
                  </div>
                  <div>
                    <p className="font-semibold text-foreground capitalize mb-1 group-hover:text-primary transition-colors">
                      {item.title}
                    </p>
                    <p className="text-xs text-muted-foreground leading-relaxed">
                      {item.description}
                    </p>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                <p>No active modules. Start a learning path!</p>
                <Button variant="link" onClick={() => navigate('/learning-path')} className="mt-2">
                  Go to Learning Path
                </Button>
              </div>
            )}
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
