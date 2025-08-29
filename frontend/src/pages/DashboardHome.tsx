import { useSupRss } from "@/context/SupRssContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";

import {
  Search, Rss, Plus, Star, Filter, ChevronDown, ChevronRight,
  Inbox, FolderOpen
} from "lucide-react";

export default function DashboardHome() {
  const {
    // data
    feeds, collections,
    // filters + dérivés
    q, setQ,
    source, setSource,
    status, setStatus,
    onlyFav, setOnlyFav,
    activeTag, setActiveTag,
    allTags, filteredArticles,
    unreadCount, favCount,
    // actions
    toggleRead, toggleFav,
  } = useSupRss();

  const formatDate = (iso: string) =>
    new Date(iso).toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });

  return (
    <>
      {/* Mobile search */}
      <div className="md:hidden">
        <div className="relative">
          <Search className="absolute left-2 top-2.5 h-4 w-4 opacity-60" />
          <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Rechercher..." className="pl-8" />
        </div>
      </div>

      {/* KPI cards */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard title="Non lus" value={unreadCount} icon={<Inbox className="h-5 w-5" />} />
        <KpiCard title="Collections" value={collections.length} icon={<FolderOpen className="h-5 w-5" />} />
        <KpiCard title="Sources" value={feeds.length} icon={<Rss className="h-5 w-5" />} />
        <KpiCard title="Favoris" value={favCount} icon={<Star className="h-5 w-5" />} />
      </section>

      {/* Filters */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2 text-base">
            <Filter className="h-4 w-4" /> Filtres & recherche
          </CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-2 lg:grid-cols-4">
          <div>
            <Label className="mb-1 inline-block">Source</Label>
            <div className="relative">
              <ChevronDown className="pointer-events-none absolute right-3 top-3 h-4 w-4 opacity-60" />
              <select
                value={source}
                onChange={(e) => setSource(e.target.value as any)}
                className="w-full h-10 rounded-md border bg-background px-3"
              >
                <option value="all">Toutes</option>
                {feeds.map((f) => (
                  <option key={f.id} value={f.id}>{f.title}</option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <Label className="mb-1 inline-block">Statut</Label>
            <Tabs value={status} onValueChange={(v) => setStatus(v as any)} className="w-full">
              <TabsList className="grid grid-cols-3 w-full">
                <TabsTrigger value="all">Tous</TabsTrigger>
                <TabsTrigger value="unread">Non lus</TabsTrigger>
                <TabsTrigger value="read">Lus</TabsTrigger>
              </TabsList>
              <TabsContent value="all" />
              <TabsContent value="unread" />
              <TabsContent value="read" />
            </Tabs>
          </div>
          <div>
            <Label className="mb-1 inline-block">Tags</Label>
            <div className="flex flex-wrap gap-2">
              <Badge onClick={() => setActiveTag(null)} variant={!activeTag ? "default" : "outline"} className="cursor-pointer">Tous</Badge>
              {allTags.map((t) => (
                <Badge key={t} onClick={() => setActiveTag(t)} variant={activeTag === t ? "default" : "outline"} className="cursor-pointer capitalize">
                  {t}
                </Badge>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <Label className="inline-flex items-center gap-2">
              <input type="checkbox" checked={onlyFav} onChange={(e) => setOnlyFav(e.target.checked)} className="h-4 w-4" />
              Favoris uniquement
            </Label>
            <p className="text-xs text-muted-foreground">Combinez les filtres pour affiner votre veille.</p>
          </div>
        </CardContent>
      </Card>

      {/* Content grid */}
      <section className="grid lg:grid-cols-3 gap-6">
        {/* Collections */}
        <Card className="lg:col-span-1">
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Mes collections</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {collections.map((c) => (
              <div key={c.id} className="rounded-xl border p-3 hover:bg-muted/40 transition">
                <div className="flex items-center justify-between">
                  <div className="font-medium">{c.name}</div>
                  <ChevronRight className="h-4 w-4 opacity-60" />
                </div>
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  {c.members.map((m) => (
                    <Badge key={m.id} variant="secondary" className="gap-1">
                      <span className="text-[10px] px-1 py-0.5 rounded bg-indigo-600 text-white">{m.role}</span>
                      {m.name}
                    </Badge>
                  ))}
                </div>
                <div className="mt-2 text-xs text-muted-foreground">{c.feedIds.length} flux liés</div>
              </div>
            ))}
            {collections.length === 0 && (
              <p className="text-sm text-muted-foreground">Aucune collection pour le moment.</p>
            )}
          </CardContent>
        </Card>

        {/* Articles */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold">Articles récents</h2>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" className="gap-2">
                <Rss className="h-4 w-4" /> Actualiser
              </Button>
              <Button size="sm" className="bg-indigo-600 text-white hover:bg-indigo-700 gap-2">
                <Plus className="h-4 w-4" /> Suivre un flux
              </Button>
            </div>
          </div>

          <div className="space-y-3">
            {filteredArticles.map((a) => (
              <article key={a.id} className="border rounded-xl p-4 hover:shadow-sm bg-card">
                <div className="flex flex-col gap-2">
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <a href={a.url} target="_blank" className="text-sm font-semibold hover:underline" rel="noreferrer">
                        {a.title}
                      </a>
                      <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                        <span className="inline-flex items-center gap-1"><Rss className="h-3 w-3" /> {a.source}</span>
                        <span>· {formatDate(a.publishedAt)}</span>
                        {a.author && <span>· {a.author}</span>}
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button variant={a.read ? "secondary" : "outline"} size="sm" onClick={() => toggleRead(a.id)}>
                        {a.read ? "Marquer non lu" : "Marquer lu"}
                      </Button>
                      <Button variant={a.favorite ? "default" : "outline"} size="icon" onClick={() => toggleFav(a.id)} aria-label="Favori">
                        <Star className={`h-4 w-4 ${a.favorite ? "fill-current" : ""}`} />
                      </Button>
                    </div>
                  </div>

                  {a.excerpt && (
                    <p className="text-sm text-muted-foreground line-clamp-2">{a.excerpt}</p>
                  )}

                  <div className="flex flex-wrap gap-2">
                    {a.tags.map((t) => (
                      <Badge key={t} variant="outline" className="capitalize">{t}</Badge>
                    ))}
                  </div>
                </div>
              </article>
            ))}
            {filteredArticles.length === 0 && (
              <Card className="border-dashed">
                <CardContent className="py-10 text-center text-sm text-muted-foreground">
                  Aucun article ne correspond aux filtres.
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </section>
    </>
  );
}

function KpiCard({ title, value, icon }: { title: string; value: number | string; icon: React.ReactNode }) {
  return (
    <Card className="overflow-hidden">
      <CardContent className="p-0">
        <div className="p-4 flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-indigo-600 text-white grid place-items-center">{icon}</div>
          <div>
            <div className="text-xs uppercase tracking-wide text-muted-foreground">{title}</div>
            <div className="text-xl font-semibold">{value}</div>
          </div>
        </div>
        <div className="h-1 bg-gradient-to-r from-indigo-600/70 via-indigo-500 to-indigo-400" />
      </CardContent>
    </Card>
  );
}
