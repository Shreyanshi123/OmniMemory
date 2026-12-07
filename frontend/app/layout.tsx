import type { Metadata, Viewport } from 'next'
import { Geist, Geist_Mono } from 'next/font/google'
import './globals.css'

const geistSans = Geist({ subsets: ['latin'], variable: '--font-geist-sans' })
const geistMono = Geist_Mono({ subsets: ['latin'], variable: '--font-geist-mono' })

export const metadata: Metadata = {
  title: { default: 'OmniMemory | Your personal knowledge space', template: '%s | OmniMemory' },
  description: 'Save notes, documents and images, then find and explore your knowledge with AI-powered search.',
  applicationName: 'OmniMemory',
}

export const viewport: Viewport = { colorScheme: 'dark', themeColor: '#0b0d12' }

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`dark ${geistSans.variable} ${geistMono.variable}`}>
      <body className="bg-background font-sans antialiased">{children}</body>
    </html>
  )
}
