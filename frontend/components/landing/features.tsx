import { FileText, Image, LockKeyhole, Search, Sparkles, Workflow } from 'lucide-react'
import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'

const features = [
  { icon: FileText, title: 'Save what matters', description: 'Keep notes and documents together in one personal knowledge space.' },
  { icon: Search, title: 'Find it by meaning', description: 'Search your saved memories with natural language instead of exact keywords.' },
  { icon: Sparkles, title: 'Ask your library', description: 'Ask questions and get answers grounded in the memories you have stored.' },
  { icon: Image, title: 'Bring in your files', description: 'Add text, PDFs and images to make your notes easier to revisit.' },
  { icon: Workflow, title: 'See the connections', description: 'Explore related memories and the links between ideas in your collection.' },
  { icon: LockKeyhole, title: 'Your own workspace', description: 'Sign in to keep your memory collection associated with your account.' },
]

export function Features() {
  return (
    <section id="features" className="relative px-4 py-24">
      <div className="mx-auto max-w-6xl">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-balance text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">A calmer way to remember</h2>
          <p className="mt-4 text-pretty text-lg leading-relaxed text-muted-foreground">Collect your knowledge, then find the useful detail when you need it.</p>
        </div>
        <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(({ icon: Icon, title, description }) => (
            <Card key={title} className="group border-border/60 bg-card/50 backdrop-blur transition-colors hover:border-primary/40">
              <CardHeader>
                <span className="mb-4 flex size-11 items-center justify-center rounded-xl bg-primary/12 text-primary transition-transform group-hover:scale-105"><Icon className="size-5" /></span>
                <CardTitle className="text-lg">{title}</CardTitle>
                <CardDescription className="leading-relaxed">{description}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
