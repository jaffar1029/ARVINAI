import { useTheme } from '../contexts/ThemeContext'
import { GlassCard } from '../components/ui/GlassCard'
import { Button } from '../components/ui/Button'
import { RotateCcw, Type, Palette, Check } from 'lucide-react'
import SEO from '../components/SEO'

export default function Settings() {
  const { theme, setTheme, availableThemes, fontSize, setFontSize, fontFamily, setFontFamily, resetSettings } = useTheme()

  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-20 relative z-10">
      <SEO title="Settings | ARVIN.AI" />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Appearance Settings</h1>
          <p className="text-muted-foreground mt-1">Customize your learning environment</p>
        </div>
        <Button variant="outline" onClick={ resetSettings } className="gap-2">
          <RotateCcw className="w-4 h-4" />
          Reset to Default
        </Button>
      </div>



      {/* Typography Section */ }
      <GlassCard className="p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-primary/20 rounded-lg text-primary border border-primary/30">
            <Type className="w-5 h-5" />
          </div>
          <h2 className="text-xl font-bold text-foreground">Typography</h2>
        </div>

        <div className="space-y-6">
          {/* Font Family */ }
          <div className="space-y-3">
            <label className="text-sm font-medium text-muted-foreground">Font Family</label>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              { [ 'Inter', 'Roboto', 'Poppins', 'Mono' ].map((font) => (
                <button
                  key={ font }
                  onClick={ () => setFontFamily(font) }
                  className={ `p-3 rounded-xl border transition-all duration-200 ${fontFamily === font
                    ? 'bg-primary/10 border-primary text-primary shadow-sm'
                    : 'bg-card border-border hover:border-primary/50 text-foreground'
                    }` }
                >
                  <span className="text-lg" style={ { fontFamily: font === 'Mono' ? '"Fira Code", monospace' : `"${font}", sans-serif` } }>Ag</span>
                  <p className="text-xs mt-1">{ font }</p>
                </button>
              )) }
            </div>
          </div>

          {/* Font Size */ }
          <div className="space-y-3">
            <div className="flex justify-between">
              <label className="text-sm font-medium text-muted-foreground">Text Size</label>
              <span className="text-sm text-primary">{ Math.round(fontSize * 100) }%</span>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm text-muted-foreground">Aa</span>
              <input
                type="range"
                min="0.8"
                max="1.4"
                step="0.1"
                value={ fontSize }
                onChange={ (e) => setFontSize(parseFloat(e.target.value)) }
                className="flex-1 h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
              />
              <span className="text-lg text-foreground font-bold">Aa</span>
            </div>
          </div>

          {/* Preview */ }
          <div className="p-4 bg-card/50 rounded-xl border border-border">
            <p className="text-foreground leading-relaxed">
              The quick brown fox jumps over the lazy dog.
              <span className="text-muted-foreground block mt-1">
                Adjust the settings above to customize your reading experience.
              </span>
            </p>
          </div>
        </div>
      </GlassCard>

      {/* Themes Section */ }
      <GlassCard className="p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-secondary/20 rounded-lg text-secondary-foreground border border-secondary/30">
            <Palette className="w-5 h-5" />
          </div>
          <h2 className="text-xl font-bold text-foreground">Themes</h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          { Object.entries(availableThemes).map(([ key, t ]) => (
            <button
              key={ key }
              onClick={ () => setTheme(key) }
              className={ `relative group overflow-hidden rounded-xl border-2 transition-all duration-300 text-left ${theme === key
                ? 'border-primary scale-[1.02] shadow-lg'
                : 'border-transparent hover:border-border hover:scale-[1.01]'
                }` }
            >
              {/* Theme Preview */ }
              <div
                className="h-24 w-full p-3 flex flex-col justify-between relative"
                style={ {
                  backgroundColor: `hsl(${t.colors.background})`,
                  color: `hsl(${t.colors.foreground})`
                } }
              >
                <div className="flex gap-2">
                  <div className="w-3 h-3 rounded-full" style={ { backgroundColor: `hsl(${t.colors.primary})` } }></div>
                  <div className="w-3 h-3 rounded-full" style={ { backgroundColor: `hsl(${t.colors.secondary})` } }></div>
                  <div className="w-3 h-3 rounded-full" style={ { backgroundColor: `hsl(${t.colors.accent})` } }></div>
                </div>
                <div className="space-y-1">
                  <div className="h-2 w-3/4 rounded opacity-50" style={ { backgroundColor: `hsl(${t.colors.foreground})` } }></div>
                  <div className="h-2 w-1/2 rounded opacity-30" style={ { backgroundColor: `hsl(${t.colors.foreground})` } }></div>
                </div>

                { theme === key && (
                  <div className="absolute top-2 right-2 bg-primary text-primary-foreground rounded-full p-1 shadow-md">
                    <Check className="w-3 h-3" />
                  </div>
                ) }
              </div>

              {/* Theme Name */ }
              <div className="p-3 bg-card border-t border-border">
                <p className="font-medium text-foreground">{ t.name }</p>
                <p className="text-xs text-muted-foreground capitalize">{ t.type } Mode</p>
              </div>
            </button>
          )) }
        </div>
      </GlassCard>
    </div >
  )
}
