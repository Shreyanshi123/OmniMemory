'use client'

import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { FolderKanban, Plus, Trash2, X } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  addMemoryToCollection,
  createCollection,
  deleteCollection,
  getCollectionMemories,
  getCollections,
  getMemories,
  removeMemoryFromCollection,
  type CollectionSummary,
} from '@/lib/api'

type MemorySummary = { id: number; title: string; summary?: string | null; source_type?: string | null }

export default function CollectionsPage() {
  const [collections, setCollections] = useState<CollectionSummary[]>([])
  const [memories, setMemories] = useState<MemorySummary[]>([])
  const [selected, setSelected] = useState<CollectionSummary | null>(null)
  const [collectionMemories, setCollectionMemories] = useState<MemorySummary[]>([])
  const [memoryToAdd, setMemoryToAdd] = useState('')
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const availableMemories = useMemo(() => {
    const assigned = new Set(collectionMemories.map((memory) => memory.id))
    return memories.filter((memory) => !assigned.has(memory.id))
  }, [memories, collectionMemories])

  async function refreshCollections(token: string, selectId?: number) {
    const next = await getCollections(token)
    setCollections(next)
    const active = next.find((item) => item.id === (selectId ?? selected?.id)) ?? next[0] ?? null
    setSelected(active)
    if (active) {
      setCollectionMemories(await getCollectionMemories(active.id, token))
    } else {
      setCollectionMemories([])
    }
  }

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (!token) {
      setError('Your session has expired. Please log in again.')
      setLoading(false)
      return
    }

    Promise.all([getCollections(token), getMemories(token)])
      .then(async ([nextCollections, nextMemories]) => {
        setCollections(nextCollections)
        setMemories(nextMemories)
        const first = nextCollections[0] ?? null
        setSelected(first)
        if (first) setCollectionMemories(await getCollectionMemories(first.id, token))
      })
      .catch((loadError) => setError(loadError instanceof Error ? loadError.message : 'Could not load collections.'))
      .finally(() => setLoading(false))
  }, [])

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const token = localStorage.getItem('token')
    if (!token || !name.trim()) return
    setSaving(true)
    setError('')
    try {
      const created = await createCollection(name, description, token)
      setName('')
      setDescription('')
      await refreshCollections(token, created.id)
    } catch (createError) {
      setError(createError instanceof Error ? createError.message : 'Could not create collection.')
    } finally {
      setSaving(false)
    }
  }

  async function handleSelect(collection: CollectionSummary) {
    const token = localStorage.getItem('token')
    if (!token) return
    setSelected(collection)
    setError('')
    try {
      setCollectionMemories(await getCollectionMemories(collection.id, token))
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Could not open collection.')
    }
  }

  async function handleAddMemory() {
    const token = localStorage.getItem('token')
    if (!token || !selected || !memoryToAdd) return
    setSaving(true)
    setError('')
    try {
      await addMemoryToCollection(selected.id, Number(memoryToAdd), token)
      setMemoryToAdd('')
      await refreshCollections(token, selected.id)
    } catch (addError) {
      setError(addError instanceof Error ? addError.message : 'Could not add memory.')
    } finally {
      setSaving(false)
    }
  }

  async function handleRemoveMemory(memoryId: number) {
    const token = localStorage.getItem('token')
    if (!token || !selected) return
    try {
      await removeMemoryFromCollection(selected.id, memoryId, token)
      await refreshCollections(token, selected.id)
    } catch (removeError) {
      setError(removeError instanceof Error ? removeError.message : 'Could not remove memory.')
    }
  }

  async function handleDeleteCollection() {
    const token = localStorage.getItem('token')
    if (!token || !selected || !window.confirm(`Delete “${selected.name}”? Your memories will stay in your library.`)) return
    try {
      await deleteCollection(selected.id, token)
      await refreshCollections(token)
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : 'Could not delete collection.')
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 lg:px-8">
      <section className="mb-8">
        <Badge variant="secondary" className="rounded-full border border-primary/15 bg-primary/5 px-3 py-1">
          <FolderKanban className="mr-1.5 size-3.5 text-primary" /> Organize your knowledge
        </Badge>
        <h1 className="mt-5 text-4xl font-semibold tracking-tight sm:text-5xl">Collections</h1>
        <p className="mt-3 max-w-2xl text-base leading-7 text-muted-foreground">Group related memories into projects, topics or anything else that makes sense to you.</p>
      </section>

      {error && <div role="alert" className="mb-6 rounded-2xl border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300">{error}</div>}

      <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
        <Card className="h-fit border-border/60 bg-card/60 backdrop-blur-xl">
          <CardHeader>
            <CardTitle>New collection</CardTitle>
            <CardDescription>Collections keep your library organized.</CardDescription>
          </CardHeader>
          <CardContent>
            <form className="space-y-3" onSubmit={handleCreate}>
              <input aria-label="Collection name" required maxLength={80} value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Product launch" className="h-11 w-full rounded-xl border border-border/70 bg-background/70 px-3 text-sm outline-none focus:border-primary/50" />
              <textarea aria-label="Collection description" maxLength={500} value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Description (optional)" rows={3} className="w-full resize-y rounded-xl border border-border/70 bg-background/70 p-3 text-sm outline-none focus:border-primary/50" />
              <Button className="w-full" disabled={saving || !name.trim()}><Plus className="mr-2 size-4" />Create collection</Button>
            </form>
            <div className="mt-6 space-y-2">
              {loading ? <p className="py-4 text-sm text-muted-foreground">Loading collections…</p> : collections.length === 0 ? <p className="py-4 text-sm text-muted-foreground">Your collections will appear here.</p> : collections.map((collection) => (
                <button key={collection.id} type="button" onClick={() => handleSelect(collection)} className={`flex w-full items-center justify-between rounded-xl border px-3 py-3 text-left transition ${selected?.id === collection.id ? 'border-primary/30 bg-primary/10' : 'border-border/50 bg-background/40 hover:bg-background/70'}`}>
                  <span className="min-w-0"><span className="block truncate text-sm font-medium">{collection.name}</span><span className="mt-1 block text-xs text-muted-foreground">{collection.description || 'No description'}</span></span>
                  <Badge variant="secondary" className="ml-2 shrink-0">{collection.memory_count}</Badge>
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card className="min-h-[420px] border-border/60 bg-card/60 backdrop-blur-xl">
          <CardHeader className="flex flex-row items-start justify-between gap-4 border-b border-border/60">
            <div><CardTitle>{selected?.name || 'Choose a collection'}</CardTitle><CardDescription className="mt-2">{selected?.description || 'Add memories to keep related ideas together.'}</CardDescription></div>
            {selected && <Button aria-label="Delete collection" title="Delete collection" variant="ghost" size="icon" onClick={handleDeleteCollection}><Trash2 className="size-4 text-red-400" /></Button>}
          </CardHeader>
          <CardContent className="space-y-5 p-5">
            {selected && <div className="flex flex-col gap-2 sm:flex-row">
              <select aria-label="Choose memory to add" value={memoryToAdd} onChange={(event) => setMemoryToAdd(event.target.value)} className="h-11 min-w-0 flex-1 rounded-xl border border-border/70 bg-background px-3 text-sm">
                <option value="">Choose a memory from your library</option>
                {availableMemories.map((memory) => <option key={memory.id} value={memory.id}>{memory.title}</option>)}
              </select>
              <Button variant="outline" disabled={!memoryToAdd || saving} onClick={handleAddMemory}><Plus className="mr-2 size-4" />Add memory</Button>
            </div>}
            {selected && collectionMemories.length === 0 && <div className="flex min-h-56 flex-col items-center justify-center rounded-2xl border border-dashed border-border/70 text-center"><FolderKanban className="size-8 text-muted-foreground" /><p className="mt-3 font-medium">This collection is empty</p><p className="mt-1 text-sm text-muted-foreground">Choose a memory above to add it here.</p></div>}
            {collectionMemories.map((memory) => <article key={memory.id} className="flex items-start justify-between gap-4 rounded-2xl border border-border/60 bg-background/40 p-4"><div className="min-w-0"><h3 className="truncate font-medium">{memory.title}</h3><p className="mt-1 line-clamp-2 text-sm text-muted-foreground">{memory.summary || 'No summary available'}</p></div><Button aria-label={`Remove ${memory.title} from collection`} title="Remove from collection" variant="ghost" size="icon" onClick={() => handleRemoveMemory(memory.id)}><X className="size-4" /></Button></article>)}
          </CardContent>
        </Card>
      </div>
    </main>
  )
}

