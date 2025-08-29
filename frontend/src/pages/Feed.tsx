import { useEffect, useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Star, RefreshCw, Upload, Download } from "lucide-react";

interface Article {
  id: number;
  title: string;
  source: string;
  tags: string[];
  favorite: boolean;
  read: boolean;
}

export default function FluxPage() {
  const [articles, setArticles] = useState<Article[]>([]);

  useEffect(() => {
    // Simulation d'API avec données texte
    const mockArticles: Article[] = [
      {
        id: 1,
        title: "Nouveau framework React",
        source: "React Blog",
        tags: ["react", "js"],
        favorite: false,
        read: false,
      },
      {
        id: 2,
        title: "Spring Boot tips",
        source: "Spring Blog",
        tags: ["java", "spring"],
        favorite: true,
        read: true,
      },
      {
        id: 3,
        title: "Tailwind v4 arrive bientôt",
        source: "TailwindCSS",
        tags: ["css", "ui"],
        favorite: false,
        read: false,
      },
    ];
    setArticles(mockArticles);
  }, []);

  const toggleFavorite = (id: number) => {
    setArticles((prev) =>
      prev.map((a) => (a.id === id ? { ...a, favorite: !a.favorite } : a))
    );
  };

  const toggleRead = (id: number) => {
    setArticles((prev) =>
      prev.map((a) => (a.id === id ? { ...a, read: !a.read } : a))
    );
  };

  // --- Export JSON ---
  const handleExport = () => {
    const dataStr = JSON.stringify(articles, null, 2);
    const blob = new Blob([dataStr], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "articles.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  // --- Import JSON ---
  const handleImport = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      try {
        const imported = JSON.parse(event.target?.result as string) as Article[];
        setArticles((prev) => {
          const existingIds = new Set(prev.map((a) => a.id));
          const merged = [
            ...prev,
            ...imported.filter((a) => !existingIds.has(a.id)),
          ];
          return merged;
        });
      } catch (error) {
        console.error("Erreur d'import JSON :", error);
        alert("Fichier invalide.");
      }
    };
    reader.readAsText(file);
  };

  return (
    <div className="p-6 space-y-6">
      {/* En-tête */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
            Flux
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Découvrez les derniers articles provenant de vos sources RSS préférées.
          </p>
        </div>

        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={handleExport}>
            <Download className="h-4 w-4 mr-2" /> Exporter
          </Button>

          <Button variant="outline" size="sm" asChild>
            <label className="flex items-center gap-2 cursor-pointer">
              <Upload className="h-4 w-4" /> Importer
              <input
                type="file"
                accept="application/json"
                className="hidden"
                onChange={handleImport}
              />
            </label>
          </Button>

          <Button variant="outline" size="sm" className="flex items-center gap-2">
            <RefreshCw className="h-4 w-4" /> Rafraîchir
          </Button>
        </div>
      </div>

      {/* Liste des articles */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {articles.length > 0 ? (
          articles.map((article) => (
            <Card
              key={article.id}
              className="shadow-md border rounded-2xl bg-white dark:bg-gray-800 hover:shadow-lg transition-shadow"
            >
              <CardContent className="p-4 space-y-3">
                <div className="flex justify-between items-start">
                  <h3 className="font-semibold text-lg text-gray-900 dark:text-gray-100 line-clamp-2">
                    {article.title}
                  </h3>
                  <Button
                    size="icon"
                    variant="ghost"
                    onClick={() => toggleFavorite(article.id)}
                  >
                    <Star
                      className={`w-5 h-5 ${
                        article.favorite
                          ? "text-yellow-500 fill-yellow-500"
                          : "text-gray-400 dark:text-gray-500"
                      }`}
                    />
                  </Button>
                </div>

                <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-1">
                  {article.source}
                </p>

                <div className="flex flex-wrap gap-2">
                  {article.tags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-1 text-xs rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300"
                    >
                      {tag}
                    </span>
                  ))}
                </div>

                <div className="flex justify-between items-center">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => toggleRead(article.id)}
                    className={
                      article.read ? "text-green-600 border-green-600" : ""
                    }
                  >
                    {article.read ? "Marqué comme lu" : "Marquer comme lu"}
                  </Button>
                  <Button size="sm" variant="link" className="text-blue-600">
                    Lire
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))
        ) : (
          <p className="text-gray-500 dark:text-gray-400 col-span-full text-center">
            Aucun article disponible
          </p>
        )}
      </div>
    </div>
  );
}
