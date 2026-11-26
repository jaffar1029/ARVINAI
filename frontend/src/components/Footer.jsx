import { Facebook, Twitter, Linkedin, Instagram, Globe } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="bg-card/50 backdrop-blur-lg border-t border-border mt-auto relative z-10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg bg-gradient-to-br from-primary to-secondary text-primary-foreground flex items-center justify-center text-xs font-bold shadow-lg shadow-primary/20">
              A
            </div>
            <span className="text-sm font-bold text-foreground">ARVIN.AI</span>
            <span className="text-xs text-muted-foreground ml-2">
              © 2025
            </span>
          </div>
          
          <div className="flex items-center gap-6">
            <div className="flex space-x-4">
              {[Facebook, Twitter, Linkedin, Instagram].map((Icon, i) => (
                <a key={i} href="#" className="w-6 h-6 rounded-full bg-secondary/20 flex items-center justify-center text-muted-foreground hover:text-primary-foreground hover:bg-primary transition-all duration-300">
                  <Icon className="w-3 h-3" />
                </a>
              ))}
            </div>
            <div className="h-4 w-px bg-border hidden md:block"></div>
            <div className="flex items-center gap-2 text-xs text-muted-foreground hover:text-foreground cursor-pointer transition-colors">
              <Globe className="w-3 h-3" />
              <span>English</span>
            </div>
          </div>
        </div>
      </div>
    </footer>
  )
}
