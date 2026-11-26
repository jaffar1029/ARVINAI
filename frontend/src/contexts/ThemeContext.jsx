import { createContext, useContext, useEffect, useState } from 'react'
import { themes } from '../lib/themes'

const ThemeContext = createContext()

export function ThemeProvider({ children }) {
  // Theme State
  const [ currentTheme, setCurrentTheme ] = useState(() => {
    if (typeof window !== 'undefined') {
      const savedTheme = localStorage.getItem('app-theme')
      if (savedTheme && themes[ savedTheme ]) {
        return savedTheme
      }
      // Fallback to system preference
      if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        return 'nord'
      }
    }
    return 'nord'
  })

  // Font Size State (1 = 100%, 1.1 = 110%, etc.)
  const [ fontSize, setFontSize ] = useState(() => {
    if (typeof window !== 'undefined') {
      const savedSize = localStorage.getItem('app-font-size')
      return savedSize ? parseFloat(savedSize) : 1
    }
    return 1
  })

  // Font Family State
  const [ fontFamily, setFontFamily ] = useState(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('app-font-family') || 'Inter'
    }
    return 'Inter'
  })

  // Apply Theme CSS Variables
  useEffect(() => {
    const root = window.document.documentElement
    const theme = themes[ currentTheme ] || themes.nord

    // Handle Tailwind 'dark' class for utility variants
    if (theme.type === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }

    // Apply CSS Variables
    Object.entries(theme.colors).forEach(([ key, value ]) => {
      root.style.setProperty(`--${key}`, value)
    })

    localStorage.setItem('app-theme', currentTheme)
  }, [ currentTheme ])

  // Apply Font Size and Family
  useEffect(() => {
    const root = window.document.documentElement
    root.style.fontSize = `${fontSize * 100}%`

    // Map friendly names to actual font families
    const fontMap = {
      'Inter': '"Inter", sans-serif',
      'Roboto': '"Roboto", sans-serif',
      'Poppins': '"Poppins", sans-serif',
      'Mono': '"Fira Code", monospace',
    }
    root.style.setProperty('--font-sans', fontMap[ fontFamily ] || fontMap[ 'Inter' ])

    localStorage.setItem('app-font-size', fontSize)
    localStorage.setItem('app-font-family', fontFamily)
  }, [ fontSize, fontFamily ])

  const toggleTheme = () => {
    setCurrentTheme((prev) => (prev === 'light' ? 'dark' : 'light'))
  }

  const resetSettings = () => {
    setCurrentTheme('light')
    setFontSize(1)
  }

  const isDarkMode = (themes[ currentTheme ] || themes.light).type === 'dark'

  return (
    <ThemeContext.Provider value={ {
      setTheme: setCurrentTheme,
      toggleTheme,
      fontSize,
      setFontSize,
      resetSettings,
      availableThemes: themes,
      isDarkMode,
      fontFamily,
      setFontFamily
    } }>
      { children }
    </ThemeContext.Provider>
  )
}

export function useTheme() {
  const context = useContext(ThemeContext)
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider')
  }
  return context
}
