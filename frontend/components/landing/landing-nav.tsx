'use client'

import { OmniLogo } from '@/components/omni-logo'
import { Button } from '@/components/ui/button'

const links = [
  { label: 'Features', href: '#features' },
  { label: 'How it Works', href: '#how-it-works' },
]

export function LandingNav({ onLogin }: { onLogin: () => void }) {
  return (
    <header className="fixed inset-x-0 top-0 z-50 flex justify-center px-4 pt-4">
      <nav className="flex w-full max-w-5xl items-center gap-4 rounded-2xl border border-border/70 bg-background/70 px-4 py-2.5 shadow-lg shadow-black/20 backdrop-blur-xl">
        <OmniLogo />
        <div className="mx-auto hidden items-center gap-1 md:flex">
          {links.map((link) => (
            <a key={link.label} href={link.href} className="rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:text-foreground">
              {link.label}
            </a>
          ))}
        </div>
        <div className="ml-auto flex items-center gap-2 md:ml-0">
          <Button variant="ghost" size="sm" onClick={onLogin}>Login</Button>
          <Button size="sm" onClick={onLogin}>Get Started</Button>
        </div>
      </nav>
    </header>
  )
}
