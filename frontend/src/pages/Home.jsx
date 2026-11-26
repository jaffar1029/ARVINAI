import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowRight, CheckCircle, Sparkles, Zap, Shield, Globe, Cpu, Layers, Code } from 'lucide-react'
import { useStore } from '../store/useStore'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { GlassCard } from '../components/ui/GlassCard'
import SEO from '../components/SEO'

export default function Home() {
  const [isLogin, setIsLogin] = useState(true)
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    full_name: '',
    target_role: ''
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  
  const navigate = useNavigate()
  const { login, register, isAuthenticated } = useStore()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (isLogin) {
        const user = await login(formData.email, formData.password)
        // alert(`Welcome back, ${user.full_name || user.email}!`) // Removed alert for cleaner UX
      } else {
        await register(formData)
      }
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  if (isAuthenticated) {
    navigate('/dashboard')
    return null
  }

  const features = [
    {
      icon: Zap,
      title: 'AI-Powered Learning',
      description: 'Personalized curriculum that adapts to your pace and goals in real-time using advanced LLMs.'
    },
    {
      icon: Shield,
      title: 'Skill Validation',
      description: 'Industry-standard assessments to prove your mastery to top employers.'
    },
    {
      icon: Globe,
      title: 'Global Community',
      description: 'Connect with peers and mentors from top tech companies worldwide.'
    }
  ]

  return (
    <div className="min-h-screen bg-background text-foreground font-sans selection:bg-primary/30 overflow-x-hidden">
      <SEO title="ARVIN.AI | The Future of Career Growth" description="Accelerate your career with AI-driven learning paths and skill assessments." />
      
      {/* Hero Section */}
      <div className="relative min-h-screen flex items-center justify-center overflow-hidden pt-20 pb-16">
        {/* Animated Gradient Mesh Background */}
        <div className="absolute inset-0 z-0">
          <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/20 rounded-full blur-[128px] animate-blob"></div>
          <div className="absolute top-[20%] right-[-10%] w-[35%] h-[35%] bg-secondary/20 rounded-full blur-[128px] animate-blob animation-delay-2000"></div>
          <div className="absolute bottom-[-10%] left-[20%] w-[45%] h-[45%] bg-purple-600/20 rounded-full blur-[128px] animate-blob animation-delay-4000"></div>
          <div className="absolute inset-0 bg-[url('/grid.svg')] bg-center [mask-image:linear-gradient(180deg,white,rgba(255,255,255,0))] opacity-20"></div>
        </div>

        {/* Floating 3D Elements (Decorative) */}
        <div className="absolute top-1/4 left-10 lg:left-20 hidden lg:block animate-float">
          <GlassCard className="p-4 w-48 rotate-[-6deg] opacity-80">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-8 h-8 rounded-lg bg-green-500/20 flex items-center justify-center text-green-500">
                <Code className="w-5 h-5" />
              </div>
              <div className="h-2 w-20 bg-secondary/20 rounded-full"></div>
            </div>
            <div className="h-2 w-32 bg-secondary/20 rounded-full mb-2"></div>
            <div className="h-2 w-24 bg-secondary/20 rounded-full"></div>
          </GlassCard>
        </div>

        <div className="absolute bottom-1/4 right-10 lg:right-20 hidden lg:block animate-float animation-delay-2000">
          <GlassCard className="p-4 w-48 rotate-[6deg] opacity-80">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center text-blue-500">
                <Cpu className="w-5 h-5" />
              </div>
              <div className="h-2 w-20 bg-secondary/20 rounded-full"></div>
            </div>
            <div className="h-2 w-32 bg-secondary/20 rounded-full mb-2"></div>
            <div className="h-2 w-24 bg-secondary/20 rounded-full"></div>
          </GlassCard>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 w-full">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            
            {/* Left Column: Content */}
            <div className="space-y-8 text-center lg:text-left">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-secondary/20 border border-border backdrop-blur-md animate-fade-in-up">
                <Sparkles className="w-4 h-4 text-primary" />
                <span className="text-sm font-medium text-muted-foreground">AI-Powered Career Acceleration</span>
              </div>
              
              <h1 className="text-5xl lg:text-7xl font-bold tracking-tight text-foreground leading-[1.1] animate-fade-in-up animation-delay-200">
                Master Your <br />
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary via-secondary to-purple-400 animate-text-shimmer bg-[length:200%_auto]">
                  Future Career
                </span>
              </h1>
              
              <p className="text-xl text-muted-foreground max-w-2xl mx-auto lg:mx-0 leading-relaxed animate-fade-in-up animation-delay-400">
                ARVIN.AI builds a personalized roadmap for your dream job. 
                Track skills, take assessments, and get hired faster with our intelligent platform.
              </p>

              <div className="flex flex-col sm:flex-row gap-4 justify-center lg:justify-start animate-fade-in-up animation-delay-600">
                <Button 
                  variant="glow" 
                  size="lg" 
                  onClick={() => document.getElementById('auth-card').scrollIntoView({ behavior: 'smooth' })}
                  className="min-w-[160px]"
                >
                  Get Started
                  <ArrowRight className="ml-2 w-5 h-5" />
                </Button>
                <Button variant="secondary" size="lg" className="min-w-[160px]">
                  View Demo
                </Button>
              </div>

              <div className="pt-8 flex items-center justify-center lg:justify-start gap-8 text-muted-foreground text-sm font-medium animate-fade-in-up animation-delay-800">
                <div className="flex items-center gap-2">
                  <CheckCircle className="w-5 h-5 text-primary" />
                  <span>No credit card required</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle className="w-5 h-5 text-primary" />
                  <span>Free for developers</span>
                </div>
              </div>
            </div>

            {/* Right Column: Auth Card */}
            <div className="flex justify-center lg:justify-end animate-fade-in-up animation-delay-400">
              <GlassCard id="auth-card" className="w-full max-w-md p-8 relative overflow-hidden group">
                {/* Card Glow Effect */}
                <div className="absolute -top-24 -right-24 w-48 h-48 bg-primary/20 rounded-full blur-3xl group-hover:bg-primary/30 transition-colors duration-500"></div>
                
                <div className="relative z-10">
                  <div className="text-center mb-8">
                    <h2 className="text-3xl font-bold text-foreground mb-2">
                      {isLogin ? 'Welcome Back' : 'Create Account'}
                    </h2>
                    <p className="text-sm text-muted-foreground">
                      {isLogin ? 'Enter your credentials to access your workspace' : 'Start your journey with ARVIN.AI today'}
                    </p>
                  </div>

                  {error && (
                    <div className="mb-6 p-4 bg-destructive/10 border border-destructive/20 rounded-xl text-destructive text-sm flex items-center gap-2 backdrop-blur-sm">
                      <Shield className="w-4 h-4" />
                      {error}
                    </div>
                  )}

                  <form onSubmit={handleSubmit} className="space-y-5">
                    {!isLogin && (
                      <>
                        <Input
                          label="Full Name"
                          placeholder="John Doe"
                          value={formData.full_name}
                          onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                          required
                          className="bg-background/50 border-border focus:border-primary/50 text-foreground placeholder:text-muted-foreground"
                        />
                        <Input
                          label="Target Role"
                          placeholder="e.g. Frontend Developer"
                          value={formData.target_role}
                          onChange={(e) => setFormData({ ...formData, target_role: e.target.value })}
                          required
                          className="bg-background/50 border-border focus:border-primary/50 text-foreground placeholder:text-muted-foreground"
                        />
                      </>
                    )}
                    
                    <Input
                      label="Email Address"
                      type="email"
                      placeholder="you@example.com"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      required
                      className="bg-background/50 border-border focus:border-primary/50 text-foreground placeholder:text-muted-foreground"
                    />
                    
                    <Input
                      label="Password"
                      type="password"
                      placeholder="••••••••"
                      value={formData.password}
                      onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                      required
                      className="bg-background/50 border-border focus:border-primary/50 text-foreground placeholder:text-muted-foreground"
                    />

                    <Button variant="gradient" type="submit" className="w-full h-12 text-lg shadow-lg shadow-primary/20" isLoading={loading}>
                      {isLogin ? 'Sign In' : 'Create Account'}
                    </Button>
                  </form>

                  <div className="mt-6 text-center">
                    <p className="text-sm text-muted-foreground">
                      {isLogin ? "Don't have an account? " : "Already have an account? "}
                      <button
                        onClick={() => {
                          setIsLogin(!isLogin)
                          setError('')
                        }}
                        className="font-semibold text-primary hover:text-primary transition-colors"
                      >
                        {isLogin ? 'Sign up' : 'Log in'}
                      </button>
                    </p>
                  </div>
                </div>
              </GlassCard>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="py-32 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-transparent to-background/50 pointer-events-none"></div>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="text-center mb-20">
            <h2 className="text-3xl md:text-5xl font-bold text-foreground mb-6">Why Choose ARVIN.AI?</h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              We combine advanced AI with proven learning methodologies to help you achieve your career goals faster.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {features.map((feature, idx) => (
              <GlassCard key={idx} className="p-8 text-center group hover:-translate-y-2 transition-transform duration-300" hoverEffect>
                <div className="w-16 h-16 bg-gradient-to-br from-primary/20 to-secondary/20 rounded-2xl flex items-center justify-center mx-auto mb-6 text-primary group-hover:scale-110 transition-transform duration-300 border border-border shadow-inner-light">
                  <feature.icon className="w-8 h-8" />
                </div>
                <h3 className="text-2xl font-bold text-foreground mb-4">{feature.title}</h3>
                <p className="text-muted-foreground leading-relaxed">
                  {feature.description}
                </p>
              </GlassCard>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
