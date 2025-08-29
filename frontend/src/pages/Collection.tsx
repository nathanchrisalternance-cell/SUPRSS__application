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
} from "lucide-react";

interface Collection {
  id: number;
  name: string;
  description: string;
  tags: string[];
  favorite: boolean;
  itemsCount: number;
}

interface Article {
  id: number;
  title: string;
  source: string;
  tags: string[];
  favorite: boolean;
  read: boolean;
  link?: string;
}

const INITIAL_COLLECTIONS: Collection[] = [
  {
    id: 1,
    name: "React & Frontend",
    description: "Articles et tutoriels sur React, Tailwind et UI/UX.",
    tags: ["react", "ui", "frontend"],
    favorite: true,
    itemsCount: 3,
  },
  {
    id: 2,
    name: "Backend Java",
    description: "Ressources autour de Spring Boot et Java moderne.",
    tags: ["spring", "java"],
    favorite: false,
    itemsCount: 2,
  },
  {
    id: 3,
    name: "Design & Inspiration",
    description: "Sources d'inspiration pour le design moderne.",
    tags: ["design", "ux"],
    favorite: false,
    itemsCount: 1,
  },
];

const INITIAL_COLLECTION_ARTICLES: Record<number, Article[]> = {
  1: [
    {
      id: 101,
      title: "Nouveau hook performant",
      source: "React Blog",
      tags: ["react", "hooks"],
      favorite: false,
      read: false,
      link: "https://reactjs.org",
    },
    {
      id: 102,
      title: "Patterns UI modernes",
      source: "Frontend Weekly",
      tags: ["ui", "design"],
      favorite: true,
      read: true,
      link: "https://frontend.example",
    },
    {
      id: 103,
      title: "Tailwind tips avancés",
      source: "TailwindCSS",
      tags: ["tailwind", "css"],
      favorite: false,
      read: false,
      link: "https://tailwindcss.com",
    },
  ],
  2: [
    {
      id: 201,
      title: "Spring Boot 3 - Nouveautés",
      source: "Baeldung",
      tags: ["spring", "java"],
      favorite: false,
      read: false,
      link: "https://baeldung.com",
    },
    {
      id: 202,
      title: "Construire des microservices",
      source: "Microservices Blog",
      tags: ["microservices"],
      favorite: true,
      read: true,
      link: "https://micro.example",
    },
  ],
  3: [
    {
      id: 301,
      title: "Design system minimal",
      source: "Design Daily",
      tags: ["design", "system"],
      favorite: false,
      read: false,
      link: "https://design.example",
    },
  ],
};

export default function CollectionPage(): JSX.Element {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [collectionArticles, setCollectionArticles] = useState<
    Record<number, Article[]>
  >({});
  const [selectedCollection, setSelectedCollection] =
    useState<Collection | null>(null);
  const [modalView, setModalView] = useState<"overview" | "explorer">(
    "overview"
  );

  // Load initial state from localStorage or seeds
  useEffect(() => {
    try {
      const rawCols = localStorage.getItem("suprss-collections");
      const rawMap = localStorage.getItem("suprss-collection-articles");
      if (rawCols) {
        setCollections(JSON.parse(rawCols));
      } else {
        setCollections(INITIAL_COLLECTIONS);
      }
      if (rawMap) {
        setCollectionArticles(JSON.parse(rawMap));
      } else {
        setCollectionArticles(INITIAL_COLLECTION_ARTICLES);
      }
    } catch (err) {
      // fallback
      setCollections(INITIAL_COLLECTIONS);
      setCollectionArticles(INITIAL_COLLECTION_ARTICLES);
    }
  }, []);

  // Persist changes
  useEffect(() => {
    try {
      localStorage.setItem("suprss-collections", JSON.stringify(collections));
    } catch {}
  }, [collections]);

  useEffect(() => {
    try {
      localStorage.setItem(
        "suprss-collection-articles",
        JSON.stringify(collectionArticles)
      );
    } catch {}
  }, [collectionArticles]);

  const toggleFavoriteCollection = useCallback((id: number) => {
    setCollections((prev) =>
      prev.map((c) => (c.id === id ? { ...c, favorite: !c.favorite } : c))
    );
  }, []);

  const openCollectionModal = useCallback((col: Collection) => {
    setSelectedCollection(col);
    setModalView("overview");
  }, []);

  const closeModal = useCallback(() => {
    setSelectedCollection(null);
    setModalView("overview");
  }, []);

  const goToExplorer = useCallback(() => {
    setModalView("explorer");
  }, []);

  // Article actions within a collection
  const toggleFavoriteArticle = (collectionId: number, articleId: number) => {
    setCollectionArticles((prev) => {
      const arr = prev[collectionId] ?? [];
      const next = arr.map((a) =>
        a.id === articleId ? { ...a, favorite: !a.favorite } : a
      );
      return { ...prev, [collectionId]: next };
    });
  };

  const toggleReadArticle = (collectionId: number, articleId: number) => {
    setCollectionArticles((prev) => {
      const arr = prev[collectionId] ?? [];
      const next = arr.map((a) =>
        a.id === articleId ? { ...a, read: !a.read } : a
      );
      return { ...prev, [collectionId]: next };
    });
  };

  const addArticleToCollection = (
    collectionId: number,
    payload: { title: string; source?: string; tags?: string[]; link?: string }
  ) => {
    const newArticle: Article = {
      id: Date.now(),
      title: payload.title,
      source: payload.source ?? "Manuel",
      tags: payload.tags ?? [],
      favorite: false,
      read: false,
      link: payload.link,
    };
    setCollectionArticles((prev) => {
      const arr = prev[collectionId]
        ? [...prev[collectionId], newArticle]
        : [newArticle];
      return { ...prev, [collectionId]: arr };
    });
    // update count in collections
    setCollections((prev) =>
      prev.map((c) =>
        c.id === collectionId
          ? { ...c, itemsCount: (c.itemsCount || 0) + 1 }
          : c
      )
    );
  };

  const removeArticleFromCollection = (
    collectionId: number,
    articleId: number
  ) => {
    setCollectionArticles((prev) => {
      const arr = (prev[collectionId] ?? []).filter((a) => a.id !== articleId);
      return { ...prev, [collectionId]: arr };
    });
    setCollections((prev) =>
      prev.map((c) =>
        c.id === collectionId
          ? { ...c, itemsCount: Math.max(0, (c.itemsCount || 1) - 1) }
          : c
      )
    );
  };

  // Remove entire collection
  const deleteCollection = (id: number) => {
    if (!confirm("Supprimer la collection ? Cette action est irreversible."))
      return;
    setCollections((prev) => prev.filter((c) => c.id !== id));
    setCollectionArticles((prev) => {
      const copy = { ...prev };
      delete copy[id];
      return copy;
    });
    if (selectedCollection?.id === id) closeModal();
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
            Collections
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Gérez vos regroupements d’articles et organisez vos flux selon vos
            besoins.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              // create a new empty collection quick
              const id = Date.now();
              const newCol: Collection = {
                id,
                name: "Nouvelle collection",
                description: "",
                tags: [],
                favorite: false,
                itemsCount: 0,
              };
              setCollections((prev) => [newCol, ...prev]);
              // open immediately for edition
              openCollectionModal(newCol);
            }}
          >
            <Plus className="h-4 w-4" /> Nouvelle collection
          </Button>
        </div>
      </div>

      {/* Grid of collections */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {collections.length > 0 ? (
          collections.map((collection) => (
            <Card
              key={collection.id}
              className="shadow-md border rounded-2xl bg-white dark:bg-gray-800 hover:shadow-lg transition-shadow"
            >
              <CardContent className="p-4 space-y-3">
                <div className="flex justify-between items-start">
                  <div className="min-w-0">
                    <h3 className="font-semibold text-lg text-gray-900 dark:text-gray-100 line-clamp-2">
                      {collection.name}
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2 mt-1">
                      {collection.description}
                    </p>
                  </div>

                  <div className="flex flex-col items-end gap-2">
                    <Button
                      size="icon"
                      variant="ghost"
                      onClick={() => toggleFavoriteCollection(collection.id)}
                    >
                      <Star
                        className={`w-5 h-5 ${
                          collection.favorite
                            ? "text-yellow-400 fill-current"
                            : "text-gray-400 dark:text-gray-300"
                        }`}
                      />
                    </Button>
                    <Button
                      size="icon"
                      variant="ghost"
                      onClick={() => deleteCollection(collection.id)}
                      title="Supprimer"
                    >
                      <Trash className="w-4 h-4 text-red-500" />
                    </Button>
                  </div>
                </div>

                <div className="flex flex-wrap gap-2">
                  {collection.tags.map((t) => (
                    <span
                      key={t}
                      className="px-2 py-1 text-xs rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300"
                    >
                      #{t}
                    </span>
                  ))}
                </div>

                <div className="flex justify-between items-center mt-2">
                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    {collection.itemsCount} articles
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
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        ) : (
          <p className="text-gray-500 dark:text-gray-400 col-span-full text-center">
            Aucune collection disponible
          </p>
        )}
      </div>

      {/* Modal */}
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
                </div>
              </div>

              <div className="flex items-center gap-2">
                <Button
                  size="icon"
                  variant="ghost"
                  onClick={() => toggleFavoriteCollection(selectedCollection.id)}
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
                      {selectedCollection.tags.map((t) => (
                        <span
                          key={t}
                          className="px-2 py-1 text-xs rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300"
                        >
                          #{t}
                        </span>
                      ))}
                    </div>

                    <p className="text-sm text-gray-600 dark:text-gray-300">
                      Cette collection contient{" "}
                      <strong>{selectedCollection.itemsCount}</strong> articles.
                    </p>

                    <div className="flex gap-2">
                      <Button onClick={goToExplorer}>Explorer</Button>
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
                    </div>
                  </div>
                </>
              ) : (
                // explorer view: list of articles in collection
                <>
                  <div className="flex items-center justify-between mb-3">
                    <h4 className="text-md font-medium text-gray-900 dark:text-gray-100">
                      Articles (
                      {(collectionArticles[selectedCollection.id] ?? []).length})
                    </h4>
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
                                  const current = prev[selectedCollection.id] ?? [];
                                  const ids = new Set(current.map((a) => a.id));
                                  const merged = [
                                    ...current,
                                    ...imported.filter((a) => !ids.has(a.id)),
                                  ];
                                  return {
                                    ...prev,
                                    [selectedCollection.id]: merged,
                                  };
                                });
                                // update count
                                setCollections((prev) =>
                                  prev.map((c) =>
                                    c.id === selectedCollection.id
                                      ? {
                                          ...c,
                                          itemsCount:
                                            (prev.find(
                                              (x) => x.id === selectedCollection.id
                                            )?.itemsCount ?? 0) +
                                            imported.filter(
                                              (a) =>
                                                !(
                                                  prev[selectedCollection.id] ?? []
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
                          const arr = collectionArticles[selectedCollection.id] ?? [];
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
                          addArticleToCollection(selectedCollection.id, {
                            title,
                            source,
                            tags: [],
                          });
                        }}
                      >
                        <Plus className="w-4 h-4" /> Ajouter
                      </Button>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-1 gap-3">
                    {(collectionArticles[selectedCollection.id] ?? []).map(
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
                                  className="text-xs bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded"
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
                                    selectedCollection.id,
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
                                    selectedCollection.id,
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
                                      selectedCollection.id,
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
                          </div>
                        </div>
                      )
                    )}
                    {(collectionArticles[selectedCollection.id] ?? []).length ===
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
                ) : (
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
                          [selectedCollection.id]: [],
                        }));
                        setCollections((prev) =>
                          prev.map((c) =>
                            c.id === selectedCollection.id
                              ? { ...c, itemsCount: 0 }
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
    </div>
  );
}