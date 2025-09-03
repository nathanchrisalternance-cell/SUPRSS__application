import { JSX, useCallback, useEffect, useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  Star,
  Plus,
  ArrowLeft,
  X,
  Trash,
  ExternalLink,
  Users,
} from "lucide-react";
import CollectionModal from "@/components/CollectionModale";
import CollectionMembersModal from "@/components/CollectionMembersModal";
import { Collection, Article } from "@/types/collection";
import { collectionsApi } from "@/api/collections/collections";

export default function CollectionPage(): JSX.Element {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [collectionArticles, setCollectionArticles] = useState<
    Record<string, Article[]>
  >({});
  const [selectedCollection, setSelectedCollection] =
    useState<Collection | null>(null);
  const [modalView, setModalView] = useState<"overview" | "explorer">(
    "overview"
  );
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isMembersModalOpen, setIsMembersModalOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  // Load collections from API for the connected user
  const loadUserCollections = useCallback(async () => {
    try {
      setIsLoading(true);
      
      // Utiliser la nouvelle méthode pour récupérer les collections de l'utilisateur
      const data = await collectionsApi.getUserCollections();
      
      // Vérifier si data est un tableau
      if (Array.isArray(data)) {
        setCollections(data);
        
        // Load articles for each collection (seulement si l'utilisateur est propriétaire)
        const articlesMap: Record<string, Article[]> = {};
        for (const collection of data) {
          if (collection.id && collection.is_owner) {
            try {
              const articles = await collectionsApi.getCollectionArticles(collection.id);
              articlesMap[collection.id] = articles;
            } catch (error) {
              console.error(`Error loading articles for collection ${collection.id}:`, error);
              articlesMap[collection.id] = [];
            }
          }
        }
        setCollectionArticles(articlesMap);
      } else {
        console.error('Expected array but got:', data);
        setCollections([]);
      }
    } catch (error) {
      console.error("Error loading user collections:", error);
      // Afficher un message d'erreur plus précis
      if (error.response?.status === 401) {
        alert("Session expirée. Veuillez vous reconnecter.");
      } else if (error.response?.status === 403) {
        alert("Vous n'avez pas les permissions nécessaires.");
      } else {
        alert("Erreur lors du chargement de vos collections. Vérifiez votre connexion.");
      }
      setCollections([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUserCollections();
  }, [loadUserCollections]);

  const handleCollectionCreated = (newCollection: Collection) => {
    setCollections(prev => [newCollection, ...prev]);
    setCollectionArticles(prev => ({ ...prev, [newCollection.id!]: [] }));
  };

  const toggleFavoriteCollection = useCallback(async (id: string) => {
    // This would require backend support for favorites
    // For now, we'll just update the UI state
    setCollections((prev) =>
      prev.map((c) => (c.id === id ? { ...c, favorite: !c.favorite } : c))
    );
  }, []);

  const openCollectionModal = useCallback((col: Collection) => {
    // Vérifier que l'utilisateur est propriétaire avant d'ouvrir le modal
    if (col.is_owner) {
      setSelectedCollection(col);
      setModalView("overview");
    } else {
      alert("Vous n'avez pas les permissions pour modifier cette collection.");
    }
  }, []);

  const closeModal = useCallback(() => {
    setSelectedCollection(null);
    setModalView("overview");
  }, []);

  const goToExplorer = useCallback(() => {
    setModalView("explorer");
  }, []);

  // Article actions within a collection
  const toggleFavoriteArticle = async (collectionId: string, articleId: number) => {
    // This would require backend support
    setCollectionArticles((prev) => {
      const arr = prev[collectionId] ?? [];
      const next = arr.map((a) =>
        a.id === articleId ? { ...a, favorite: !a.favorite } : a
      );
      return { ...prev, [collectionId]: next };
    });
  };

  const toggleReadArticle = async (collectionId: string, articleId: number) => {
    // This would require backend support
    setCollectionArticles((prev) => {
      const arr = prev[collectionId] ?? [];
      const next = arr.map((a) =>
        a.id === articleId ? { ...a, read: !a.read } : a
      );
      return { ...prev, [collectionId]: next };
    });
  };

  const addArticleToCollection = async (
    collectionId: string,
    payload: { title: string; source?: string; tags?: string[]; link?: string }
  ) => {
    try {
      const newArticle = await collectionsApi.addArticleToCollection(collectionId, {
        title: payload.title,
        source: payload.source ?? "Manuel",
        tags: payload.tags ?? [],
        link: payload.link,
        favorite: false,
        read: false,
      });
      
      setCollectionArticles((prev) => {
        const arr = prev[collectionId]
          ? [...prev[collectionId], newArticle]
          : [newArticle];
        return { ...prev, [collectionId]: arr };
      });
      
      // Update count in collections
      setCollections((prev) =>
        prev.map((c) =>
          c.id === collectionId
            ? { ...c, articles_count: (c.articles_count || 0) + 1 }
            : c
        )
      );
    } catch (error) {
      console.error("Error adding article to collection:", error);
      alert("Erreur lors de l'ajout de l'article");
    }
  };

  const removeArticleFromCollection = async (
    collectionId: string,
    articleId: number
  ) => {
    try {
      // This would require a DELETE endpoint for collection articles
      // For now, we'll just update the UI
      setCollectionArticles((prev) => {
        const arr = (prev[collectionId] ?? []).filter((a) => a.id !== articleId);
        return { ...prev, [collectionId]: arr };
      });
      setCollections((prev) =>
        prev.map((c) =>
          c.id === collectionId
            ? { ...c, articles_count: Math.max(0, (c.articles_count || 1) - 1) }
            : c
        )
      );
    } catch (error) {
      console.error("Error removing article from collection:", error);
      alert("Erreur lors de la suppression de l'article");
    }
  };

  // Remove entire collection (vérifier les permissions)
  const deleteCollection = async (id: string) => {
    if (!confirm("Supprimer la collection ? Cette action est irreversible."))
      return;
    
    try {
      await collectionsApi.deleteCollection(id);
      setCollections((prev) => prev.filter((c) => c.id !== id));
      setCollectionArticles((prev) => {
        const copy = { ...prev };
        delete copy[id];
        return copy;
      });
      if (selectedCollection?.id === id) closeModal();
    } catch (error) {
      console.error("Error deleting collection:", error);
      if (error.response?.status === 403) {
        alert("Vous n'avez pas les permissions pour supprimer cette collection.");
      } else {
        alert("Erreur lors de la suppression de la collection");
      }
    }
  };

  // Small helper for modal keyboard/overlay closing
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeModal();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [closeModal]);

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
            Mes Collections
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Gérez vos collections personnelles d'articles.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsCreateModalOpen(true)}
          >
            <Plus className="h-4 w-4" /> Nouvelle collection
          </Button>
        </div>
      </div>

      {/* Loading state */}
      {isLoading && (
        <div className="text-center py-8">
          <p className="text-gray-500">Chargement de vos collections...</p>
        </div>
      )}

      {/* Grid of collections */}
      {!isLoading && (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {collections.length > 0 ? (
            collections.map((collection) => (
              <Card
                key={collection.id}
                className="shadow-md border-2 rounded-2xl hover:shadow-lg transition-all duration-200"
                style={{
                  borderColor: collection.color || "#e5e7eb",
                  backgroundColor: collection.color ? `${collection.color}1A` : undefined,
                }}
              >
                <CardContent className="p-4 space-y-3">
                  <div className="flex justify-between items-start">
                    <div className="min-w-0">
                      <h3
                        className="font-semibold text-lg line-clamp-2"
                        style={{ color: collection.color || "#111827" }}
                      >
                        {collection.name}
                      </h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2 mt-1">
                        {collection.description}
                      </p>
                      {!collection.is_owner && (
                        <p className="text-xs text-blue-500 mt-1">
                          Collection partagée
                        </p>
                      )}
                    </div>

                    <div className="flex flex-col items-end gap-2">
                      <Button
                        size="icon"
                        variant="ghost"
                        onClick={() => toggleFavoriteCollection(collection.id!)}
                      >
                        <Star
                          className={`w-5 h-5 ${
                            collection.favorite
                              ? "text-yellow-400 fill-current"
                              : "text-gray-400 dark:text-gray-300"
                          }`}
                        />
                      </Button>
                      {collection.is_owner && (
                        <Button
                          size="icon"
                          variant="ghost"
                          onClick={() => deleteCollection(collection.id!)}
                          title="Supprimer"
                        >
                          <Trash className="w-4 text-red-500" />
                        </Button>
                      )}
                    </div>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    {collection.tags?.map((t) => (
                      <span
                        key={t}
                        className="px-2 py-1 text-xs rounded-full"
                        style={{
                          backgroundColor: collection.color ? `${collection.color}30` : "#f3f4f6",
                          color: collection.color || "#374151",
                        }}
                      >
                        #{t}
                      </span>
                    ))}
                  </div>

                  <div className="flex justify-between items-center mt-2">
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      {collection.articles_count || 0} articles
                    </p>
                    <div className="flex items-center gap-2">
                      <Button
                        size="sm"
                        variant="link"
                        onClick={() => openCollectionModal(collection)}
                        className="text-blue-600 dark:text-indigo-300"
                      >
                        Voir
                      </Button>
                      {collection.is_owner && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setSelectedCollection(collection);
                            setModalView("explorer");
                          }}
                        >
                          Explorer
                        </Button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))
          ) : (
            <p className="text-gray-500 dark:text-gray-400 col-span-full text-center">
              Aucune collection disponible. Créez votre première collection !
            </p>
          )}
        </div>
      )}

      {/* Modal de création de collection */}
      <CollectionModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onCollectionCreated={handleCollectionCreated}
      />

      {/* Modal de détail de collection */}
      {selectedCollection && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4"
          onClick={(e) => {
            if (e.target === e.currentTarget) closeModal();
          }}
        >
          <div className="w-full max-w-3xl rounded-2xl bg-white dark:bg-gray-900 shadow-xl overflow-hidden">
            {/* Modal header */}
            <div className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-800">
              <div className="flex items-center gap-3">
                {modalView === "explorer" ? (
                  <Button
                    size="icon"
                    variant="ghost"
                    onClick={() => setModalView("overview")}
                  >
                    <ArrowLeft className="w-5 h-5" />
                  </Button>
                ) : null}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                    {selectedCollection.name}
                  </h3>
                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    {selectedCollection.description || "Aucune description"}
                  </p>
                  {!selectedCollection.is_owner && (
                    <p className="text-xs text-blue-500 mt-1">
                      Collection créée par {selectedCollection.created_by_username}
                    </p>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-2">
                {/* Bouton pour gérer les membres */}
                <Button
                  size="icon"
                  variant="ghost"
                  onClick={() => setIsMembersModalOpen(true)}
                  title="Gérer les membres"
                >
                  <Users className="w-5 h-5" />
                </Button>
                <Button
                  size="icon"
                  variant="ghost"
                  onClick={() => toggleFavoriteCollection(selectedCollection.id!)}
                >
                  <Star
                    className={`w-5 h-5 ${
                      selectedCollection.favorite
                        ? "text-yellow-400 fill-current"
                        : "text-gray-400 dark:text-gray-300"
                    }`}
                  />
                </Button>
                <Button size="icon" variant="ghost" onClick={closeModal}>
                  <X className="w-5 h-5" />
                </Button>
              </div>
            </div>

            {/* Modal body */}
            <div className="p-4 max-h-[70vh] overflow-auto">
              {modalView === "overview" ? (
                <>
                  <div className="space-y-3">
                    <div className="flex flex-wrap gap-2">
                      {selectedCollection.tags?.map((t) => (
                        <span
                          key={t}
                          className="px-2 py-1 text-xs rounded-full"
                          style={{
                            backgroundColor: selectedCollection.color ? `${selectedCollection.color}30` : "#f3f4f6",
                            color: selectedCollection.color || "#374151",
                          }}
                        >
                          #{t}
                        </span>
                      ))}
                    </div>

                    <p className="text-sm text-gray-600 dark:text-gray-300">
                      Cette collection contient{" "}
                      <strong>{selectedCollection.articles_count || 0}</strong> articles.
                    </p>

                    <div className="flex gap-2">
                      <Button onClick={goToExplorer}>Explorer</Button>
                      {selectedCollection.is_owner && (
                        <Button
                          variant="outline"
                          onClick={() => {
                            // Quick edit name (prompt for simplicity)
                            const newName = prompt(
                              "Modifier le nom de la collection",
                              selectedCollection.name
                            );
                            if (newName !== null && newName.trim() !== "") {
                              setCollections((prev) =>
                                prev.map((c) =>
                                  c.id === selectedCollection.id
                                    ? { ...c, name: newName }
                                    : c
                                )
                              );
                              setSelectedCollection((prev) =>
                                prev ? { ...prev, name: newName } : prev
                              );
                            }
                          }}
                        >
                          Renommer
                        </Button>
                      )}
                    </div>
                  </div>
                </>
              ) : (
                // explorer view: list of articles in collection
                <>
                  <div className="flex items-center justify-between mb-3">
                    <h4 className="text-md font-medium text-gray-900 dark:text-gray-100">
                      Articles (
                      {(collectionArticles[selectedCollection.id!] ?? []).length})
                    </h4>
                    {selectedCollection.is_owner && (
                      <div className="flex items-center gap-2">
                        <label className="flex items-center gap-2 cursor-pointer">
                          <input
                            type="file"
                            accept="application/json"
                            onChange={(e) => {
                              const f = e.target.files?.[0];
                              if (!f) return;
                              const reader = new FileReader();
                              reader.onload = (ev) => {
                                try {
                                  const imported = JSON.parse(
                                    String(ev.target?.result)
                                  ) as Article[];
                                  // merge without duplicates by id
                                  setCollectionArticles((prev) => {
                                    const current = prev[selectedCollection.id!] ?? [];
                                    const ids = new Set(current.map((a) => a.id));
                                    const merged = [
                                      ...current,
                                      ...imported.filter((a) => !ids.has(a.id)),
                                    ];
                                    return {
                                      ...prev,
                                      [selectedCollection.id!]: merged,
                                    };
                                  });
                                  // update count
                                  setCollections((prev) =>
                                    prev.map((c) =>
                                      c.id === selectedCollection.id
                                        ? {
                                            ...c,
                                            articles_count:
                                              (prev.find(
                                                (x) => x.id === selectedCollection.id
                                              )?.articles_count ?? 0) +
                                              imported.filter(
                                                (a) =>
                                                  !(
                                                    prev[selectedCollection.id!] ?? []
                                                  ).some((x) => x.id === a.id)
                                              ).length,
                                          }
                                        : c
                                    )
                                  );
                                } catch (err) {
                                  alert("Fichier JSON invalide.");
                                }
                              };
                              reader.readAsText(f);
                              // reset input
                              (e.target as HTMLInputElement).value = "";
                            }}
                            className="hidden"
                            id="import-articles"
                          />
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() =>
                              document.getElementById("import-articles")?.click()
                            }
                          >
                            Importer JSON
                          </Button>
                        </label>

                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            // export current collection articles
                            const arr = collectionArticles[selectedCollection.id!] ?? [];
                            const blob = new Blob([JSON.stringify(arr, null, 2)], {
                              type: "application/json",
                            });
                            const url = URL.createObjectURL(blob);
                            const a = document.createElement("a");
                            a.href = url;
                            a.download = `${selectedCollection.name.replace(
                              /\s+/g,
                              "_"
                            )}_articles.json`;
                            a.click();
                            URL.revokeObjectURL(url);
                          }}
                        >
                          Exporter JSON
                        </Button>

                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() => {
                            // quick add (prompt)
                            const title = prompt("Titre de l'article");
                            if (!title) return;
                            const source = prompt("Source (ex: Blog)") ?? "Manuel";
                            addArticleToCollection(selectedCollection.id!, {
                              title,
                              source,
                              tags: [],
                            });
                          }}
                        >
                          <Plus className="w-4 h-4" /> Ajouter
                        </Button>
                      </div>
                    )}
                  </div>

                  <div className="grid md:grid-cols-1 gap-3">
                    {(collectionArticles[selectedCollection.id!] ?? []).map(
                      (article) => (
                        <div
                          key={article.id}
                          className="rounded-xl border bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-800 p-3 flex items-start justify-between gap-3"
                        >
                          <div className="min-w-0">
                            <a
                              href={article.link ?? "#"}
                              target="_blank"
                              rel="noreferrer"
                              className="text-sm font-semibold text-gray-900 dark:text-gray-100 hover:underline line-clamp-2"
                            >
                              {article.title}
                            </a>
                            <p className="text-xs text-gray-500 dark:text-gray-400">
                              {article.source}
                            </p>
                            <div className="flex gap-2 mt-2 flex-wrap">
                              {article.tags.map((t) => (
                                <span
                                  key={t}
                                  className="text-xs px-2 py-1 rounded"
                                  style={{
                                    backgroundColor: selectedCollection.color ? `${selectedCollection.color}30` : "#f3f4f6",
                                    color: selectedCollection.color || "#374151",
                                  }}
                                >
                                  #{t}
                                </span>
                              ))}
                            </div>
                          </div>

                          <div className="flex flex-col items-end gap-2">
                            <div className="flex items-center gap-2">
                              <Button
                                size="icon"
                                variant="ghost"
                                onClick={() =>
                                  toggleFavoriteArticle(
                                    selectedCollection.id!,
                                    article.id
                                  )
                                }
                              >
                                <Star
                                  className={`w-4 h-4 ${
                                    article.favorite
                                      ? "text-yellow-400 fill-current"
                                      : "text-gray-400 dark:text-gray-300"
                                  }`}
                                />
                              </Button>
                              <Button
                                size="icon"
                                variant="ghost"
                                onClick={() =>
                                  toggleReadArticle(
                                    selectedCollection.id!,
                                    article.id
                                  )
                                }
                              >
                                {article.read ? (
                                  <span className="text-sm text-green-500">
                                    Lu
                                  </span>
                                ) : (
                                  <span className="text-sm text-gray-500">
                                    Non lu
                                  </span>
                                )}
                              </Button>
                            </div>
                            {selectedCollection.is_owner && (
                              <div className="flex items-center gap-2">
                                <Button
                                  size="icon"
                                  variant="ghost"
                                  onClick={() => {
                                    if (
                                      confirm(
                                        "Supprimer cet article de la collection ?"
                                      )
                                    )
                                      removeArticleFromCollection(
                                        selectedCollection.id!,
                                        article.id
                                      );
                                  }}
                                >
                                  <Trash className="w-4 h-4 text-red-500" />
                                </Button>
                                {article.link && (
                                  <a
                                    href={article.link}
                                    target="_blank"
                                    rel="noreferrer"
                                  >
                                    <ExternalLink className="w-4 h-4 text-blue-600" />
                                  </a>
                                )}
                              </div>
                            )}
                          </div>
                        </div>
                      )
                    )}
                    {(collectionArticles[selectedCollection.id!] ?? []).length ===
                      0 && (
                      <p className="text-center text-sm text-gray-500 dark:text-gray-400">
                        Aucun article dans cette collection
                      </p>
                    )}
                  </div>
                </>
              )}
            </div>

            {/* Modal footer */}
            <div className="flex items-center justify-between gap-3 p-4 border-t border-gray-200 dark:border-gray-800">
              <div className="text-sm text-gray-600 dark:text-gray-400">
                {/* contextual hint */}
                {modalView === "overview"
                  ? "Vue rapide de la collection"
                  : "Gérez les articles de la collection"}
              </div>
              <div className="flex items-center gap-2">
                <Button variant="outline" onClick={closeModal}>
                  Fermer
                </Button>
                {modalView === "overview" ? (
                  <Button onClick={() => setModalView("explorer")}>
                    Explorer
                  </Button>
                ) : selectedCollection.is_owner && (
                  <Button
                    variant="destructive"
                    onClick={() => {
                      // quick bulk delete example
                      if (
                        confirm(
                          "Supprimer tous les articles de cette collection ?"
                        )
                      ) {
                        setCollectionArticles((prev) => ({
                          ...prev,
                          [selectedCollection.id!]: [],
                        }));
                        setCollections((prev) =>
                          prev.map((c) =>
                            c.id === selectedCollection.id
                              ? { ...c, articles_count: 0 }
                              : c
                          )
                        );
                      }
                    }}
                  >
                    Vider
                  </Button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Modal de gestion des membres */}
      {selectedCollection && (
        <CollectionMembersModal
          isOpen={isMembersModalOpen}
          onClose={() => setIsMembersModalOpen(false)}
          collection={selectedCollection}
          onUpdate={loadUserCollections}
        />
      )}
    </div>
  );
}