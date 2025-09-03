// src/pages/FluxPage.tsx
import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { RefreshCw, Trash2, CheckCircle, AlertCircle, Download, Upload, Rss, Globe, Calendar } from "lucide-react";
import { useSupRss } from "@/context/SupRssContext";
import api from "@/api";
import { getFeeds, getMyFeeds, updateFeedNow, deleteFeed } from "@/api/feeds";
import { getFeedSources } from "@/api/feeds/source";
import { Feed } from "@/api/feeds";
import type { FeedSource } from "@/api/feeds/source";

export default function FluxPage() {
  const { feeds: contextFeeds } = useSupRss();
  const [feeds, setFeeds] = useState<Feed[]>([]);
  const [sources, setSources] = useState<FeedSource[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 🔁 Charger les sources
  useEffect(() => {
    const loadSources = async () => {
      try {
        console.log("📡 [FluxPage] Chargement des sources...");
        const data = await getFeedSources(api)();
        console.log("✅ Sources chargées :", data);
        setSources(data);
      } catch (err) {
        console.error("❌ Échec du chargement des sources", err);
      }
    };
    loadSources();
  }, []);

  // 🔁 Charger les flux
  const loadFeeds = async () => {
    setLoading(true);
    setError(null);

    try {
      let rawFeeds: Feed[] = [];

      if (Array.isArray(contextFeeds) && contextFeeds.length > 0) {
        rawFeeds = contextFeeds;
      } else {
        try {
          const myFeeds = await getMyFeeds(api)();
          rawFeeds = [...myFeeds.owned, ...myFeeds.subscribed];
        } catch (err) {
          const res = await getFeeds(api)();
          rawFeeds = res.results;
        }
      }

      // 🔗 Map des sources par nom (normalisé)
      const sourceByName = new Map(
        sources.map((s) => [s.name.toLowerCase().trim(), s])
      );

      // 🔗 Associer chaque flux à sa source via `source_name`
      const enrichedFeeds = rawFeeds.map((feed) => {
        const sourceName = typeof feed.source_name === "string" ? feed.source_name.trim() : "";
        if (!sourceName) {
          console.warn(`⚠️ [FluxPage] Pas de source_name pour "${feed.title}"`);
          return { ...feed, source: undefined };
        }

        const normalized = sourceName.toLowerCase();
        const matchedSource = sourceByName.get(normalized);

        if (matchedSource) {
          console.log(`🔗 [Match] "${feed.title}" → Source: "${matchedSource.name}"`);
          return { ...feed, source: matchedSource };
        }

        console.warn(`⚠️ [FluxPage] Source non trouvée pour "${sourceName}" (flux: ${feed.title})`);
        return { ...feed, source: undefined };
      });

      setFeeds(enrichedFeeds);
    } catch (err: any) {
      console.error("❌ [FluxPage] Erreur chargement flux", err);
      setError(err.message || "Erreur réseau");
    } finally {
      setLoading(false);
    }
  };

  // 🔁 Charger quand les sources sont prêtes
  useEffect(() => {
    if (sources.length > 0) {
      loadFeeds();
    }
  }, [sources]);

  // 🔄 Actions
  const handleUpdateNow = async (id: string) => {
    try {
      await updateFeedNow(api)(id);
      loadFeeds();
    } catch (err) {
      alert("Échec de mise à jour.");
    }
  };

  const handleDelete = async (id: string, title: string) => {
    if (!window.confirm(`Supprimer "${title}" ?`)) return;
    try {
      await deleteFeed(api)(id);
      setFeeds(prev => prev.filter(f => f.id !== id));
    } catch (err: any) {
      alert(err.response?.data?.message || "Échec.");
    }
  };

  // 📥 Export des flux au format JSON
  const handleExport = () => {
    try {
      const exportData = {
        version: "1.0",
        exportDate: new Date().toISOString(),
        feeds: feeds.map(feed => ({
          id: feed.id,
          title: feed.title,
          description: feed.description,
          url: feed.url,
          source_name: feed.source_name,
          category: feed.category,
          language: feed.language,
          status: feed.status,
          articles_count: feed.articles_count,
          created_at: feed.created_at,
          updated_at: feed.updated_at
        }))
      };

      const dataStr = JSON.stringify(exportData, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(dataBlob);
      
      const link = document.createElement('a');
      link.href = url;
      link.download = `mes-flux-rss-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch (err) {
      alert("Erreur lors de l'export");
    }
  };

  // 📤 Import des flux depuis JSON
  const handleImport = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    
    input.onchange = (event) => {
      const file = (event.target as HTMLInputElement).files?.[0];
      if (!file) return;

      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const jsonData = JSON.parse(e.target?.result as string);
          
          if (!jsonData.feeds || !Array.isArray(jsonData.feeds)) {
            alert("Format JSON invalide");
            return;
          }

          // Pour la démo, on affiche juste les données importées
          console.log("📥 Flux importés :", jsonData.feeds);
          alert(`${jsonData.feeds.length} flux importés avec succès!\n(Voir la console pour les détails)`);
          
          // Ici vous pourriez ajouter la logique pour créer les flux via l'API
          // Par exemple: createMultipleFeeds(jsonData.feeds)
          
        } catch (err) {
          alert("Erreur lors de la lecture du fichier JSON");
        }
      };
      reader.readAsText(file);
    };
    
    input.click();
  };

  // 🔹 Badge statut amélioré
  const getStatusBadge = (status: Feed["status"]) => {
    const configs = {
      active: {
        icon: <CheckCircle className="inline w-3 h-3 mr-1" />,
        styles: "bg-gradient-to-r from-green-100 to-emerald-100 text-green-800 dark:from-green-900/40 dark:to-emerald-900/40 dark:text-green-200 border border-green-200 dark:border-green-700"
      },
      updating: {
        icon: <RefreshCw className="inline w-3 h-3 mr-1 animate-spin" />,
        styles: "bg-gradient-to-r from-blue-100 to-cyan-100 text-blue-800 dark:from-blue-900/40 dark:to-cyan-900/40 dark:text-blue-200 border border-blue-200 dark:border-blue-700"
      },
      error: {
        icon: <AlertCircle className="inline w-3 h-3 mr-1" />,
        styles: "bg-gradient-to-r from-red-100 to-rose-100 text-red-800 dark:from-red-900/40 dark:to-rose-900/40 dark:text-red-200 border border-red-200 dark:border-red-700"
      },
      paused: {
        icon: null,
        styles: "bg-gradient-to-r from-gray-100 to-slate-100 text-gray-800 dark:from-gray-700/40 dark:to-slate-700/40 dark:text-gray-300 border border-gray-200 dark:border-gray-600"
      }
    };

    const config = configs[status] || configs.paused; // Fallback au cas où le status n'existe pas
    return (
      <span className={`px-3 py-1 text-xs rounded-full font-medium ${config.styles}`}>
        {config.icon}
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </span>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50/30 to-indigo-50/50 dark:from-gray-900 dark:via-gray-800/50 dark:to-gray-900">
      <div className="p-6 space-y-8">
        {/* En-tête modernisé */}
        <div className="text-center space-y-4">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-orange-400 to-red-500 rounded-2xl shadow-lg">
            <Rss className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-gray-900 via-gray-800 to-gray-900 dark:from-white dark:via-gray-200 dark:to-white bg-clip-text text-transparent">
              Mes Flux RSS
            </h1>
            <p className="text-lg text-gray-600 dark:text-gray-400 mt-2">
              Gérez et organisez vos sources d'actualités en temps réel
            </p>
          </div>
        </div>

        {/* Barre d'actions améliorée */}
        <div className="flex flex-wrap justify-center gap-4">
          <Button 
            onClick={loadFeeds} 
            disabled={loading}
            size="lg"
            className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white shadow-lg hover:shadow-xl transition-all duration-200"
          >
            {loading ? (
              <>
                <RefreshCw className="h-5 w-5 mr-2 animate-spin" /> 
                Chargement...
              </>
            ) : (
              <>
                <RefreshCw className="h-5 w-5 mr-2" /> 
                Rafraîchir
              </>
            )}
          </Button>
          
          <Button 
            onClick={handleExport}
            size="lg"
            variant="outline"
            className="bg-white dark:bg-gray-800 border-2 border-green-200 dark:border-green-700 text-green-700 dark:text-green-300 hover:bg-green-50 dark:hover:bg-green-900/20 shadow-lg hover:shadow-xl transition-all duration-200"
          >
            <Download className="h-5 w-5 mr-2" />
            Exporter JSON
          </Button>
          
          <Button 
            onClick={handleImport}
            size="lg"
            variant="outline"
            className="bg-white dark:bg-gray-800 border-2 border-purple-200 dark:border-purple-700 text-purple-700 dark:text-purple-300 hover:bg-purple-50 dark:hover:bg-purple-900/20 shadow-lg hover:shadow-xl transition-all duration-200"
          >
            <Upload className="h-5 w-5 mr-2" />
            Importer JSON
          </Button>
        </div>

       

        {/* Erreur stylisée */}
        {error && (
          <div className="max-w-4xl mx-auto">
            <div className="p-6 bg-gradient-to-r from-red-50 to-rose-50 dark:from-red-900/20 dark:to-rose-900/20 text-red-700 dark:text-red-300 rounded-2xl border border-red-200 dark:border-red-700 shadow-lg">
              <div className="flex items-center">
                <AlertCircle className="h-6 w-6 mr-3 flex-shrink-0" />
                <div>
                  <strong className="font-semibold">Erreur de chargement</strong>
                  <p className="mt-1">{error}</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Grille des flux améliorée */}
        <div className="max-w-7xl mx-auto">
          {feeds.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
              {feeds.map((feed) => (
                <Card 
                  key={feed.id} 
                  className="group bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-xl hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 rounded-3xl overflow-hidden"
                >
                  {/* Header avec gradient */}
                  <div className="h-2 bg-gradient-to-r from-blue-400 via-purple-500 to-pink-500"></div>
                  
                  <CardHeader className="pb-4 space-y-3">
                    <div className="flex justify-between items-start gap-3">
                      <CardTitle className="text-xl font-bold text-gray-900 dark:text-gray-100 line-clamp-2 leading-tight">
                        {feed.title}
                      </CardTitle>
                      {getStatusBadge(feed.status)}
                    </div>
                    
                    {/* Infos source avec icônes */}
                    <div className="flex items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
                      <div className="flex items-center gap-1">
                        <Globe className="w-4 h-4" />
                        <span className="font-medium">
                          {feed.source?.name || feed.source_name || "Source inconnue"}
                        </span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Calendar className="w-4 h-4" />
                        <span>{feed.articles_count} article{feed.articles_count !== 1 ? "s" : ""}</span>
                      </div>
                    </div>
                  </CardHeader>

                  <CardContent className="space-y-6">
                    {/* Description */}
                    <p className="text-gray-700 dark:text-gray-300 line-clamp-3 leading-relaxed">
                      {feed.description || "Aucune description disponible pour ce flux RSS."}
                    </p>

                    {/* Tags stylisés */}
                    <div className="flex flex-wrap gap-2">
                      {feed.category && (
                        <span
                          className="px-3 py-1.5 text-xs font-semibold rounded-full shadow-sm"
                          style={{ 
                            backgroundColor: `${feed.category.color}15`, 
                            color: feed.category.color,
                            border: `1px solid ${feed.category.color}30`
                          }}
                        >
                          {feed.category.name}
                        </span>
                      )}
                      <span className="px-3 py-1.5 text-xs font-semibold rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 border border-gray-200 dark:border-gray-600">
                        {(feed.language || "en").toUpperCase()}
                      </span>
                    </div>

                    {/* Actions avec style moderne */}
                    <div className="grid grid-cols-2 gap-3 pt-2">
                      <Button 
                        size="sm" 
                        variant="outline" 
                        onClick={() => handleUpdateNow(feed.id)}
                        className="bg-white/50 dark:bg-gray-700/50 border-blue-200 dark:border-blue-700 text-blue-700 dark:text-blue-300 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-all duration-200"
                      >
                        <RefreshCw className="h-4 w-4 mr-2" /> 
                        Actualiser
                      </Button>
                      
                      <Button 
                        size="sm" 
                        variant="destructive"
                        onClick={() => handleDelete(feed.id, feed.title)}
                        className="bg-gradient-to-r from-red-500 to-rose-600 hover:from-red-600 hover:to-rose-700 shadow-lg hover:shadow-xl transition-all duration-200"
                      >
                        <Trash2 className="h-4 w-4 mr-2" />
                        Supprimer
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            !loading && (
              <div className="text-center py-20">
                <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-gray-200 to-gray-300 dark:from-gray-700 dark:to-gray-600 rounded-full mb-6">
                  <Rss className="w-10 h-10 text-gray-500 dark:text-gray-400" />
                </div>
                <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-2">
                  Aucun flux configuré
                </h3>
                <p className="text-gray-500 dark:text-gray-400 max-w-md mx-auto">
                  Commencez par ajouter vos premiers flux RSS ou importez une configuration existante.
                </p>
              </div>
            )
          )}
        </div>

        {/* Loading state amélioré */}
        {loading && feeds.length === 0 && (
          <div className="text-center py-20">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-blue-100 to-indigo-200 dark:from-blue-900/30 dark:to-indigo-900/30 rounded-full mb-6">
              <RefreshCw className="w-10 h-10 text-blue-600 dark:text-blue-400 animate-spin" />
            </div>
            <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-2">
              Chargement en cours...
            </h3>
            <p className="text-gray-500 dark:text-gray-400">
              Récupération de vos flux RSS
            </p>
          </div>
        )}
      </div>
    </div>
  );
}