import { Card, CardContent } from '@/components/ui/card'

const highlights = [
  { number: '01', title: 'Capture', detail: 'Save notes, documents and images as memories.' },
  { number: '02', title: 'Connect', detail: 'Use semantic search to bring related ideas together.' },
  { number: '03', title: 'Recall', detail: 'Ask a question and return to what you saved.' },
]

export function Testimonials() {
  return (
    <section className="relative px-4 py-24">
      <div className="mx-auto max-w-6xl">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-balance text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">From scattered files to useful answers</h2>
          <p className="mt-4 text-pretty text-lg leading-relaxed text-muted-foreground">A simple loop for turning the things you save into knowledge you can use.</p>
        </div>
        <div className="mt-14 grid gap-4 md:grid-cols-3">
          {highlights.map((item) => (
            <Card key={item.number} className="border-border/60 bg-card/50 backdrop-blur">
              <CardContent className="flex h-full flex-col gap-4 pt-6">
                <span className="text-sm font-semibold tracking-widest text-primary">{item.number}</span>
                <h3 className="text-xl font-semibold text-foreground">{item.title}</h3>
                <p className="leading-relaxed text-muted-foreground">{item.detail}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
