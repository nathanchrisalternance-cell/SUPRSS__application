import { useSupRss } from "@/context/SupRssContext"; 
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";
import { useEffect, useState } from "react";
import api from "@/api";
import { useNavigate } from "react-router-dom";

import {
  Search, Rss, Plus, Star, Filter, ChevronDown, ChevronRight,
  Inbox, FolderOpen, BookOpen, FileText, Users
} from "lucide-react";

// Interface pour les collections API
interface ApiCollection {
  id: string;
  name: string;
  description?: string;
  members: Array<{
    id: string;
    name: string;
    role: string;
  }>;
  feeds_count?: number;
  articles_count?: number;
  created_at: string;
  updated_at: string;
}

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

  const [articlesCount, setArticlesCount] = useState(0);
  const [sourcesCount, setSourcesCount] = useState(0);
  const [feedsCount, setFeedsCount] = useState(0);
  const [dynamicCollections, setDynamicCollections] = useState<ApiCollection[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  // Récupérer le nombre d'articles
  useEffect(() => {
    const fetchArticlesCount = async () => {
      try {
        const response = await api.get('/articles/', {
          params: { page_size: 1 } // On ne veut que le count
        });
        setArticlesCount(response.data.count || 0);
      } catch (error) {
        console.error('Erreur lors de la récupération du nombre d\'articles:', error);
        setArticlesCount(0); // Fallback
      }
    };

    fetchArticlesCount();
  }, []);

  // Récupérer le nombre de sources
  useEffect(() => {
    const fetchSourcesCount = async () => {
      try {
        const response = await api.get('/sources/', {
          params: { page_size: 1 } // On ne veut que le count
        });
        setSourcesCount(response.data.count || 0);
      } catch (error) {
        console.error('Erreur lors de la récupération du nombre de sources:', error);
        setSourcesCount(0); // Fallback
      }
    };

    fetchSourcesCount();
  }, []);

  // Récupérer le nombre total de flux
  useEffect(() => {
    const fetchFeedsCount = async () => {
      try {
        const response = await api.get('/feeds/', {
          params: { page_size: 1 } // On ne veut que le count
        });
        
        // Selon la structure de votre API, le count peut être à différents endroits
        if (response.data.count !== undefined) {
          setFeedsCount(response.data.count);
        } else if (response.data.total_count !== undefined) {
          setFeedsCount(response.data.total_count);
        } else if (Array.isArray(response.data)) {
          setFeedsCount(response.data.length);
        } else {
          console.warn('Format de réponse inattendu pour /feeds/', response.data);
          setFeedsCount(feeds.length); // Fallback sur les feeds du contexte
        }
      } catch (error) {
        console.error('Erreur lors de la récupération du nombre de flux:', error);
        setFeedsCount(feeds.length); // Fallback sur les feeds du contexte
      }
    };

    fetchFeedsCount();
  }, [feeds.length]);

  // Récupérer les collections dynamiques depuis l'API
  useEffect(() => {
    const fetchCollections = async () => {
      try {
        setLoading(true);
        const response = await api.get('/collections/');
        
        // Gérer différents formats de réponse API
        let collectionsData: ApiCollection[] = [];
        
        if (Array.isArray(response.data)) {
          collectionsData = response.data;
        } else if (response.data.results && Array.isArray(response.data.results)) {
          collectionsData = response.data.results;
        } else if (response.data.items && Array.isArray(response.data.items)) {
          collectionsData = response.data.items;
        } else {
          console.warn('Format de réponse API inattendu:', response.data);
        }
        
        setDynamicCollections(collectionsData);
      } catch (error) {
        console.error('Erreur lors de la récupération des collections:', error);
        // En cas d'erreur, convertir les collections du contexte en format API
        const convertedCollections: ApiCollection[] = collections.map(col => ({
          id: col.id,
          name: col.name,
          members: col.members || [],
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }));
        setDynamicCollections(convertedCollections);
      } finally {
        setLoading(false);
      }
    };

    fetchCollections();
  }, [collections]);

  const formatDate = (iso: string) => {
    try {
      return new Date(iso).toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
    } catch (error) {
      return "Date invalide";
    }
  };

  // Fonction pour naviguer vers la page d'une collection
  const navigateToCollection = (collectionId: string) => {
    navigate(`/collection/${collectionId}`);
  };

  // Si les données sont en cours de chargement
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-muted-foreground">Chargement des données...</p>
        </div>
      </div>
    );
  }

  return (
    <>
      {/* Mobile search */}
      <div className="md:hidden mb-4">
        <div className="relative">
          <Search className="absolute left-2 top-2.5 h-4 w-4 opacity-60" />
          <Input 
            value={q} 
            onChange={(e) => setQ(e.target.value)} 
            placeholder="Rechercher..." 
            className="pl-8" 
          />
        </div>
      </div>

      {/* KPI cards */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <KpiCard title="Collections" value={dynamicCollections.length} icon={<FolderOpen className="h-5 w-5" />} />
        <KpiCard title="Sources" value={sourcesCount} icon={<Rss className="h-5 w-5" />} />
        <KpiCard title="Flux" value={feedsCount} icon={<BookOpen className="h-5 w-5" />} />
        <KpiCard title="Articles" value={articlesCount} icon={<FileText className="h-5 w-5" />} />
      </section>

      {/* Le reste du code reste inchangé */}
      {/* Filters */}
      <Card className="mb-6">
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
                <option value="all">Toutes les sources</option>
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
            <CardTitle className="text-base flex items-center justify-between">
              <span>Mes collections</span>
              <Button 
                variant="ghost" 
                size="sm" 
                onClick={() => navigate('/collection')}
                className="text-xs h-7"
              >
                Voir tout
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {dynamicCollections.slice(0, 5).map((collection) => (
              <div 
                key={collection.id} 
                className="rounded-xl border p-3 hover:bg-muted/40 transition cursor-pointer"
                onClick={() => navigateToCollection(collection.id)}
              >
                <div className="flex items-center justify-between">
                  <div className="font-medium">{collection.name}</div>
                  <ChevronRight className="h-4 w-4 opacity-60" />
                </div>
                
                {collection.description && (
                  <p className="text-sm text-muted-foreground mt-1 line-clamp-2">
                    {collection.description}
                  </p>
                )}
                
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  {collection.members && collection.members.slice(0, 3).map((member) => (
                    <Badge key={member.id} variant="secondary" className="gap-1 text-xs">
                      <Users className="h-3 w-3" />
                      {member.name}
                      <span className="text-[10px] px-1 py-0.5 rounded bg-indigo-600 text-white ml-1">
                        {member.role}
                      </span>
                    </Badge>
                  ))}
                  {collection.members && collection.members.length > 3 && (
                    <Badge variant="outline" className="text-xs">
                      +{collection.members.length - 3} autres
                    </Badge>
                  )}
                </div>
                
                <div className="mt-2 flex justify-between text-xs text-muted-foreground">
                  {collection.feeds_count !== undefined && (
                    <span>{collection.feeds_count} flux</span>
                  )}
                  {collection.articles_count !== undefined && (
                    <span>{collection.articles_count} articles</span>
                  )}
                  <span>
                    {formatDate(collection.updated_at)}
                  </span>
                </div>
              </div>
            ))}
            
            {dynamicCollections.length === 0 && (
              <div className="text-center py-6">
                <FolderOpen className="h-12 w-12 text-muted-foreground mx-auto mb-3 opacity-50" />
                <p className="text-sm text-muted-foreground">Aucune collection pour le moment.</p>
                <Button 
                  className="mt-3 gap-2" 
                  size="sm"
                  onClick={() => navigate('/collection')}
                >
                  <Plus className="h-4 w-4" /> Créer une collection
                </Button>
              </div>
            )}
            
            {dynamicCollections.length > 5 && (
              <div className="pt-2 border-t">
                <Button 
                  variant="ghost" 
                  className="w-full gap-2 text-xs" 
                  onClick={() => navigate('/collection')}
                >
                  Voir les {dynamicCollections.length - 5} collections supplémentaires
                  <ChevronRight className="h-3 w-3" />
                </Button>
              </div>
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