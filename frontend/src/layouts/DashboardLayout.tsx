import { useEffect, useState, useRef } from "react";
import { Outlet, NavLink, useNavigate } from "react-router-dom";
import api from "@/api";
import { categoriesApi } from '@/api/category';
import { collectionsApi } from '@/api/collections/collections';
import { getFeedStats } from '@/api/feeds';
import {
  Menu, Bell, Sun, Moon, ChevronDown,
  LogOut, Settings, Inbox, FolderOpen, Rss, Bookmark, Users2, Plus,
  MessageCircle,Layers
} from "lucide-react";
import type { FeedCategory } from "@/api/category";
import { useSupRss } from "@/context/SupRssContext";
import { Collection } from "@/context/SupRssContext";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem,
  DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger
} from "@/components/ui/dropdown-menu";
import {
  Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle, DialogTrigger
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";

// 🔹 Imports des intercepteurs API
import { createFeed, validateFeedUrl, createFeedSource, getFeedSources } from '@/api/feeds';

export default function DashboardLayout() {
  const {
    q, setQ,
    collections, feeds, favCount,
    addFeed, addCollection,
  } = useSupRss();

  // Dark mode
  const [dark, setDark] = useState(false);
  useEffect(() => {
    const root = document.documentElement;
    if (dark) root.classList.add("dark");
    else root.classList.remove("dark");
  }, [dark]);

  // Mobile sidebar
  const [openSidebar, setOpenSidebar] = useState(false);
  const [feedCount, setFeedCount] = useState<number>(0);
  const [collectionCount, setCollectionCount] = useState<number>(0);
  // Dialogs
  const [addFeedOpen, setAddFeedOpen] = useState(false);
  const [addColOpen, setAddColOpen] = useState(false);
  const [addArticleOpen, setAddArticleOpen] = useState(false);
  const [addSourceOpen, setAddSourceOpen] = useState(false);
  const [categories, setCategories] = useState<FeedCategory[]>([]);
  // Sources dynamiques
  const [sources, setSources] = useState<any[]>([]);
  const [totalArticles, setTotalArticles] = useState<number>(0);

  // Références aux formulaires
  const sourceFormRef = useRef<HTMLFormElement>(null);
  const feedFormRef = useRef<HTMLFormElement>(null);
  const articleFormRef = useRef<HTMLFormElement>(null);
  useEffect(() => {
  const loadStats = async () => {
    try {
      const stats = await getFeedStats(api)();
      console.log("📊 Stats globales :", stats);
      setTotalArticles(stats.total_articles);
    } catch (error) {
      console.error("❌ Impossible de charger le nombre total d'articles :", error);
      // Optionnel : fallback si erreur
      setTotalArticles(0);
    }
  };

  loadStats();

  // Rafraîchir toutes les 30 secondes
  const interval = setInterval(loadStats, 30000);
  return () => clearInterval(interval);
}, [api]);
  useEffect(() => {
  const loadCollectionCount = async () => {
    try {
      const count = await collectionsApi.getCollectionsCount();
      setCollectionCount(count);
    } catch (error) {
      console.error("❌ Impossible de charger le nombre de collections :", error);
      // Fallback : utiliser la longueur du contexte
      setCollectionCount(collections.length);
    }
  };

  loadCollectionCount();

  // Optionnel : rafraîchir toutes les 30 secondes
  const interval = setInterval(loadCollectionCount, 30000);
  return () => clearInterval(interval);
}, []);
  useEffect(() => {
  const loadStats = async () => {
    try {
      const stats = await getFeedStats(api)();
      console.log("📊 Stats des flux :", stats);
      setFeedCount(stats.total_feeds);
    } catch (error) {
      console.error("❌ Impossible de charger les stats des flux :", error);
      // Optionnel : fallback sur feeds.length si erreur
      setFeedCount(feeds.length);
    }
  };

  loadStats();

  // Optionnel : rafraîchir toutes les 30 secondes
  const interval = setInterval(loadStats, 30000);

  return () => clearInterval(interval);
}, [api]);
  useEffect(() => {
  const loadCategories = async () => {
    try {
      console.log("🔍 Chargement des catégories...");
      const data = await categoriesApi.getCategories(api);
      console.log("✅ Catégories chargées :", data);
      setCategories(data);
    } catch (error) {
      console.error("❌ Erreur lors du chargement des catégories :", error);
      alert("Impossible de charger les catégories. Vérifiez votre connexion.");
    }
  };

  loadCategories();
}, [api]); // Dépendance : instance API
  // Charger les sources au montage
  useEffect(() => {
    const loadSources = async () => {
      try {
        console.log("🔍 Chargement des sources en cours...");
        const data = await getFeedSources(api)();
        console.log("✅ Sources chargées :", data);
        setSources(data);
      } catch (error) {
        console.error("❌ Erreur de chargement des sources :", error);
      }
    };
    loadSources();
  }, []);

  // 🔍 DEBUG : affiche les flux disponibles avec leurs ID
  useEffect(() => {
    console.log("🔍 [DEBUG] feeds disponibles avec ID :", feeds);
    feeds.forEach(f => console.log(`📌 Flux: "${f.title}" → ID: ${f.id}`));
  }, [feeds]);

  // ✅ Créer une source
  const handleAddSource = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = sourceFormRef.current;
    if (!form) {
      console.error("❌ Formulaire introuvable (ref null)");
      return;
    }

    const fd = new FormData(form);
    const name = String(fd.get("source-name") || "").trim();
    const url = String(fd.get("source-url") || "").trim();
    const description = String(fd.get("source-description") || "").trim();
    const language = String(fd.get("source-language") || "").trim();
    const country = String(fd.get("source-country") || "").trim();
    const timezone = String(fd.get("source-timezone") || "").trim();
    const is_active = fd.get("source-is-active") === "on";

    console.log("📝 Données du formulaire de source :", { name, url, description, language, country, timezone, is_active });

    if (!name) {
      alert("❌ Le nom est obligatoire.");
      return;
    }
    if (!url) {
      alert("❌ L'URL est obligatoire.");
      return;
    }

    const payload = {
      name,
      url,
      description: description || null,
      language: language || null,
      country: country || null,
      timezone: timezone || null,
      is_active,
    };

    console.log("📤 Envoi du payload à createFeedSource :", payload);

    try {
      const newSource = await createFeedSource(api)(payload);
      console.log("✅ Source créée avec succès :", newSource);

      setSources((prev) => [newSource, ...prev]);
      console.log("📌 Source ajoutée à l'état local.");

      alert("✅ Source créée avec succès !");
      form.reset();
      console.log("🔄 Formulaire réinitialisé.");
      setAddSourceOpen(false);
      console.log("🚪 Modale de création de source fermée.");
    } catch (error: any) {
      console.error("❌ Erreur lors de la création de la source :", error);
      if (error.response?.data) {
        const errors = error.response.data;
        let errorMsg = "Impossible de créer la source :\n";
        Object.keys(errors).forEach(key => {
          errorMsg += `- ${key}: ${JSON.stringify(errors[key])}\n`;
        });
        alert(errorMsg);
      } else {
        alert("❌ Erreur réseau ou serveur.");
      }
    }
  };

  // ✅ Créer un flux
  const handleAddFeed = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = feedFormRef.current;
    if (!form) {
      console.error("❌ Formulaire introuvable (ref est null)");
      return;
    }

    const fd = new FormData(form);
    const title = String(fd.get("title") || "").trim();
    const url = String(fd.get("url") || "").trim();
    const description = String(fd.get("description") || "").trim();
    const sourceId = fd.get("source");
    const categoryId = fd.get("category");
    const updateFrequency = Number(fd.get("update_frequency")) || 60;
    const maxArticles = Number(fd.get("max_articles")) || 100;

    console.log("📝 handleAddFeed - Données récupérées :", { title, url, description, sourceId, categoryId, updateFrequency, maxArticles });

    if (!title) {
      alert("❌ Le titre est obligatoire.");
      return;
    }
    if (!url) {
      alert("❌ L'URL du flux est obligatoire.");
      return;
    }
    if (!sourceId) {
      alert("❌ Vous devez sélectionner une source.");
      return;
    }

    if (!url.startsWith("http://") && !url.startsWith("https://")) {
      alert("❌ L'URL doit commencer par http:// ou https://");
      return;
    }

    try {
      await validateFeedUrl(api)(url);
      console.log("✅ URL du flux validée avec succès");
    } catch (error: any) {
      console.error("❌ Échec de la validation du flux :", error);
      if (error.response?.data) {
        const errors = error.response.data;
        console.error("📡 Erreur retournée par le backend :", errors);
        alert(`❌ Impossible de valider le flux :\n${JSON.stringify(errors, null, 2)}`);
      } else {
        alert("❌ Erreur réseau ou le flux n'est pas accessible.");
      }
      return;
    }

    const payload = {
      title,
      url,
      description: description || null,
      source: sourceId as string,
      category: categoryId ? (categoryId as string) : null,
      update_frequency: updateFrequency,
      max_articles: maxArticles,
    };

    console.log("📤 Envoi du payload à createFeed :", payload);

    try {
      const newFeed = await createFeed(api)(payload);
      console.log("✅ Flux créé avec succès (backend) :", newFeed);
      addFeed(newFeed);

      alert("✅ Flux créé avec succès !");
      form.reset();
      setAddFeedOpen(false);
    } catch (error: any) {
      console.error("❌ Erreur lors de la création du flux :", error);
      if (error.response?.data) {
        const errors = error.response.data;
        let errorMsg = "Impossible de créer le flux :\n";
        Object.keys(errors).forEach((key) => {
          errorMsg += `- ${key}: ${JSON.stringify(errors[key])}\n`;
        });
        alert(errorMsg);
      } else {
        alert("❌ Erreur réseau ou serveur.");
      }
    }
  };

  const handleAddCollection = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const name = String(fd.get("name") || "Nouvelle collection");
    const feedIds = String(fd.get("feedIds") || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const col = {
      id: `col-${Date.now()}`,
      name,
      members: [
        { 
          id: "u1", 
          name: "Hope", 
          role: "owner"
        }
      ] as { id: string; name: string; role: "owner" | "editor" | "viewer" }[],
      feedIds,
    } as Collection;

    addCollection(col);
    setAddColOpen(false);
    e.currentTarget.reset();
  };

  // ✅ Créer un article
  const handleAddArticle = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = articleFormRef.current;
    if (!form) {
      console.error("❌ Formulaire introuvable");
      return;
    }

    const fd = new FormData(form);
    const title = String(fd.get("article-title") || "").trim();
    const link = String(fd.get("article-url") || "").trim();
    const feedId = fd.get("article-feed") as string;
    const collectionId = fd.get("article-collection") as string | null;

    console.log("📝 handleAddArticle - Données récupérées :", { title, link, feedId, collectionId });

    if (!title) {
      alert("❌ Le titre est obligatoire.");
      return;
    }
    if (!link) {
      alert("❌ L'URL est obligatoire.");
      return;
    }
    if (!feedId) {
      alert("❌ Vous devez sélectionner un flux.");
      return;
    }

    const payload = {
      title,
      link,
      description: String(fd.get("article-description") || "").trim() || null,
      content: String(fd.get("article-content") || "").trim() || null,
      image_url: String(fd.get("article-image_url") || "").trim() || null,
      author: String(fd.get("article-author") || "").trim() || null,
      published_date: fd.get("article-published_date") || new Date().toISOString(),
      feed: feedId,
      categories: [],
      status: "published",
      language: "fr",
      tags: { tags: [] },
      content_type: "html",
    };

    console.log("📤 Envoi du payload à /articles/ :", payload);

    try {
      const response = await api.post("/articles/", payload);
      console.log("✅ Article créé :", response.data);

      if (collectionId) {
        await api.post("/article-collections/", {
          article: response.data.id,
          collection: collectionId,
        });
        console.log("📌 Article ajouté à la collection :", collectionId);
      }

      alert("✅ Article créé avec succès !");
      form.reset();
      setAddArticleOpen(false);
    } catch (error: any) {
      console.error("❌ Erreur API :", error);
      if (error.response?.data) {
        const errors = error.response.data;
        console.error("📡 Erreurs backend :", errors);
        alert("❌ Impossible de créer l'article :\n" + JSON.stringify(errors, null, 2));
      } else {
        alert("❌ Erreur réseau ou serveur.");
      }
    }
  };

  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await api.post("/auth/logout/");
    } catch (error) {
      console.error("Erreur lors de la déconnexion :", error);
    } finally {
      localStorage.removeItem("authToken");
      localStorage.removeItem("refreshToken");
      navigate("/signIn");
    }
  };

  // Vérification auth
  useEffect(() => {
    const token = localStorage.getItem("authToken");
    if (!token) {
      navigate("/signIn");
    }
  }, [navigate]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-muted/40 to-background text-foreground">
      {/* Top bar */}
      <header className="sticky top-0 z-40 backdrop-blur border-b supports-[backdrop-filter]:bg-background/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center gap-3">
          <Button variant="ghost" size="icon" className="md:hidden" onClick={() => setOpenSidebar(true)}>
            <Menu className="h-5 w-5" />
          </Button>

          <div className="hidden md:flex items-center gap-2">
            <div className="h-8 w-8 rounded-xl bg-indigo-600 text-white grid place-items-center font-bold">S</div>
            <span className="font-semibold tracking-tight">SUPRSS</span>
          </div>

          <div className="flex-1" />

          {/* Search */}
          <div className="hidden md:flex items-center w-[380px]">
            <div className="relative w-full">
              <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Rechercher..." className="pl-8" />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" size="icon" className="hidden sm:inline-flex">
              <Bell className="h-4 w-4" />
            </Button>
            <Button variant="outline" size="icon" onClick={() => setDark(!dark)}>
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="gap-2">
                  <Avatar className="h-6 w-6"><AvatarFallback>HP</AvatarFallback></Avatar>
                  <span className="hidden sm:inline">Hope</span>
                  <ChevronDown className="h-4 w-4 opacity-60" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-48">
                <DropdownMenuLabel>Mon compte</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="gap-2"><Settings className="h-4 w-4" /> Paramètres</DropdownMenuItem>
                <DropdownMenuItem className="gap-2 text-red-600" onClick={handleLogout}>
                  <LogOut className="h-4 w-4" /> Déconnexion
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </header>

      {/* Sidebar */}
      <aside className="hidden md:flex fixed left-0 top-16 bottom-0 w-[260px] border-r bg-background/95 backdrop-blur z-30">
        <div className="flex flex-col w-full h-full p-4">
         <nav className="space-y-1 overflow-y-auto pr-1">
  <SideLink to="/" icon={<Inbox className="h-4 w-4" />} label="Tableau de bord" />
 <SideLink to="/category" icon={<Layers className="h-4 w-4" />} label="Category" badge={categories.length} />
<SideLink to="/collection" icon={<FolderOpen className="h-4 w-4" />} label="Collections" badge={collectionCount} />
<SideLink to="/fluxPage" icon={<Rss className="h-4 w-4" />} label="Sources / Flux" badge={feedCount} />
<SideLink to="/article" icon={<Bookmark className="h-4 w-4" />} label="Articles" badge={totalArticles} />  <SideLink to="/shared" icon={<Users2 className="h-4 w-4" />} label="Partagés" />
  <SideLink to="/discussions" icon={<MessageCircle className="h-4 w-4" />} label="Discussions" />
  <SideLink to="/settings" icon={<Settings className="h-4 w-4" />} label="Paramètres" />
</nav>

          <div className="mt-6 space-y-2">
            {/* Ajouter un flux */}
            <Dialog open={addFeedOpen} onOpenChange={setAddFeedOpen}>
              <DialogTrigger asChild>
                <Button className="w-full gap-2 bg-indigo-600 text-white hover:bg-indigo-700">
                  <Plus className="h-4 w-4" /> Ajouter un flux
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-lg">
                <DialogHeader>
                  <DialogTitle>Ajouter un flux RSS</DialogTitle>
                </DialogHeader>
                <form ref={feedFormRef} onSubmit={handleAddFeed} className="space-y-4">
                  <div className="grid gap-2">
                    <Label htmlFor="title">Titre du flux *</Label>
                    <Input id="title" name="title" placeholder="Le Monde – Une" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="url">URL du flux RSS *</Label>
                    <Input id="url" name="url" type="url" placeholder="https://www.lemonde.fr/rss/une.xml" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="description">Description</Label>
                    <Textarea id="description" name="description" placeholder="Brève description" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source">Source *</Label>
                    <select id="source" name="source" className="h-10 rounded-md border bg-background px-3 w-full" required>
                      <option value="">Sélectionnez une source</option>
                      {sources.map((s) => (
                        <option key={s.id} value={s.id}>{s.name}</option>
                      ))}
                    </select>
                  </div>
                 <div className="grid gap-2">
  <Label htmlFor="category">Catégorie</Label>
  <select
    id="category"
    name="category"
    className="h-10 rounded-md border bg-background px-3 w-full"
  >
    <option value="">Aucune</option>
    {categories.length === 0 ? (
      <option disabled>Chargement des catégories...</option>
    ) : (
      categories.map((cat) => (
        <option key={cat.id} value={cat.id}>
          {cat.name} {cat.parent_name ? ` (${cat.parent_name})` : ""}
        </option>
      ))
    )}
  </select>
</div>
                  <div className="grid gap-2">
                    <Label htmlFor="update_frequency">Fréquence de mise à jour *</Label>
                    <select id="update_frequency" name="update_frequency" className="h-10 rounded-md border bg-background px-3 w-full" defaultValue="60">
                      <option value="5">5 minutes</option>
                      <option value="15">15 minutes</option>
                      <option value="30">30 minutes</option>
                      <option value="60">1 heure</option>
                      <option value="180">3 heures</option>
                      <option value="360">6 heures</option>
                      <option value="720">12 heures</option>
                      <option value="1440">1 jour</option>
                    </select>
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="max_articles">Nombre max d'articles</Label>
                    <Input id="max_articles" name="max_articles" type="number" min="1" max="1000" defaultValue="100" className="h-10" />
                  </div>
                  <DialogFooter>
                    <Button type="button" variant="outline" onClick={() => setAddFeedOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Ajouter</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>

            {/* Créer une source */}
            <Dialog open={addSourceOpen} onOpenChange={setAddSourceOpen}>
              <DialogTrigger asChild>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" /> Créer une source
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-lg">
                <DialogHeader>
                  <DialogTitle>Créer une source de flux</DialogTitle>
                </DialogHeader>
                <form ref={sourceFormRef} onSubmit={handleAddSource} className="space-y-4">
                  <div className="grid gap-2">
                    <Label htmlFor="source-name">Nom du site *</Label>
                    <Input id="source-name" name="source-name" placeholder="Le Monde, BBC..." required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source-url">URL du site *</Label>
                    <Input id="source-url" name="source-url" type="url" placeholder="https://www.lemonde.fr" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source-description">Description</Label>
                    <Textarea id="source-description" name="source-description" placeholder="Journal d'information..." />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source-language">Langue (fr, en...)</Label>
                    <Input id="source-language" name="source-language" placeholder="fr" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source-country">Pays (FR, US...)</Label>
                    <Input id="source-country" name="source-country" placeholder="FR" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="source-timezone">Fuseau horaire</Label>
                    <Input id="source-timezone" name="source-timezone" placeholder="Europe/Paris" />
                  </div>
                  <div className="flex items-center space-x-2">
                    <input type="checkbox" id="source-is-active" name="source-is-active" defaultChecked />
                    <Label htmlFor="source-is-active">Source active</Label>
                  </div>
                  <DialogFooter>
                    <Button type="button" variant="outline" onClick={() => setAddSourceOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Créer</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>

            {/* ✅ Créer un article */}
            <Dialog open={addArticleOpen} onOpenChange={setAddArticleOpen}>
              <DialogTrigger asChild>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" /> Ajouter un article
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-xl">
                <DialogHeader>
                  <DialogTitle>Ajouter un article manuellement</DialogTitle>
                </DialogHeader>
                <form ref={articleFormRef} onSubmit={handleAddArticle} className="flex flex-col max-h-[70vh]">
                  <div className="flex-1 overflow-y-auto space-y-4 p-1 pr-4">
                    <div className="grid gap-2">
                      <Label htmlFor="article-title">Titre *</Label>
                      <Input id="article-title" name="article-title" placeholder="Titre de l'article" required />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-url">URL de l'article *</Label>
                      <Input id="article-url" name="article-url" type="url" placeholder="https://exemple.com/article" required />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-description">Description</Label>
                      <Textarea id="article-description" name="article-description" placeholder="Résumé de l'article" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-content">Contenu (HTML)</Label>
                      <Textarea id="article-content" name="article-content" placeholder="Contenu complet en HTML..." rows={4} />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-image_url">Image (URL)</Label>
                      <Input id="article-image_url" name="article-image_url" type="url" placeholder="https://exemple.com/image.jpg" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-author">Auteur</Label>
                      <Input id="article-author" name="article-author" placeholder="Nom de l'auteur" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-feed">Flux source *</Label>
                      <select
                        id="article-feed"
                        name="article-feed"
                        className="h-10 rounded-md border bg-background px-3 w-full"
                        required
                      >
                        <option value="">Sélectionnez un flux</option>
                        {feeds.length === 0 ? (
                          <option disabled>Aucun flux disponible</option>
                        ) : (
                          feeds.map((f) => (
                            <option key={f.id} value={f.id}>
                              {f.title} (ID: {f.id.slice(0, 8)}...)
                            </option>
                          ))
                        )}
                      </select>
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-published_date">Date de publication</Label>
                      <Input id="article-published_date" name="article-published_date" type="datetime-local" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-language">Langue</Label>
                      <Input id="article-language" name="article-language" placeholder="fr" defaultValue="fr" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-tags">Tags (séparés par des virgules)</Label>
                      <Input id="article-tags" name="article-tags" placeholder="actualité, politique, france" />
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-status">Statut</Label>
                      <select id="article-status" name="article-status" className="h-10 rounded-md border bg-background px-3 w-full" defaultValue="published">
                        <option value="published">Publié</option>
                        <option value="draft">Brouillon</option>
                        <option value="archived">Archivé</option>
                      </select>
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-content_type">Type de contenu</Label>
                      <select id="article-content_type" name="article-content_type" className="h-10 rounded-md border bg-background px-3 w-full" defaultValue="html">
                        <option value="html">HTML</option>
                        <option value="markdown">Markdown</option>
                        <option value="text">Texte brut</option>
                      </select>
                    </div>
                    <div className="grid gap-2">
                      <Label htmlFor="article-collection">Ajouter à une collection (optionnel)</Label>
                      <select id="article-collection" name="article-collection" className="h-10 rounded-md border bg-background px-3 w-full">
                        <option value="">Aucune</option>
                        {collections.map((c) => (
                          <option key={c.id} value={c.id}>{c.name}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                  <DialogFooter className="mt-4 pt-2">
                    <Button type="button" variant="outline" onClick={() => setAddArticleOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Créer</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>

            {/* Autres modals */}
            <Dialog open={addColOpen} onOpenChange={setAddColOpen}>
              {/* ... */}
            </Dialog>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="md:pl-[260px]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <main className="space-y-6">
            <Outlet />
          </main>
        </div>
      </div>

      {/* Mobile sidebar */}
      {openSidebar && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div className="absolute inset-0 bg-black/40" onClick={() => setOpenSidebar(false)} />
          <div className="absolute left-0 top-0 h-full w-80 bg-background border-r p-4 flex flex-col gap-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-xl bg-indigo-600 text-white grid place-items-center font-bold">S</div>
                <span className="font-semibold tracking-tight">SUPRSS</span>
              </div>
              <Button variant="ghost" size="icon" onClick={() => setOpenSidebar(false)}>✕</Button>
            </div>
        <nav className="space-y-1 flex-1 overflow-y-auto">
  <SideLink to="/" icon={<Inbox className="h-4 w-4" />} label="Tableau de bord" />
 <SideLink to="/category" icon={<Layers className="h-4 w-4" />} label="Category" badge={categories.length} />
<SideLink to="/collection" icon={<FolderOpen className="h-4 w-4" />} label="Collections" badge={collectionCount} />
<SideLink to="/fluxPage" icon={<Rss className="h-4 w-4" />} label="Sources / Flux" badge={feedCount} />
<SideLink to="/article" icon={<Bookmark className="h-4 w-4" />} label="Articles" badge={totalArticles} />  <SideLink to="/shared" icon={<Users2 className="h-4 w-4" />} label="Partagés" />
  <SideLink to="/discussions" icon={<MessageCircle className="h-4 w-4" />} label="Discussions" />
  <SideLink to="/settings" icon={<Settings className="h-4 w-4" />} label="Paramètres" />
</nav>
            <div className="mt-auto grid gap-2">
              <Button className="gap-2 bg-indigo-600 text-white hover:bg-indigo-700" onClick={() => setAddFeedOpen(true)}>
                <Plus className="h-4 w-4" /> Ajouter un flux
              </Button>
              <Button variant="outline" className="gap-2" onClick={() => setAddSourceOpen(true)}>
                <Plus className="h-4 w-4" /> Créer une source
              </Button>
            
              <Button variant="outline" className="gap-2" onClick={() => setAddArticleOpen(true)}>
                <Plus className="h-4 w-4" /> Ajouter un article
              </Button>
            </div>
          </div>
        </div>
      )}

      <footer className="py-10 text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} InfoFlux Pro — SUPRSS
      </footer>
    </div>
  );
}

// SideLink
function SideLink({ to, icon, label, badge }: { to: string; icon: React.ReactNode; label: string; badge?: number }) {
  return (
    <NavLink
      to={to}
      end
      className={({ isActive }) =>
        `w-full flex items-center justify-between gap-3 rounded-xl px-3 py-2 text-sm transition border ${
          isActive ? "bg-indigo-50 border-indigo-200 dark:bg-indigo-950/30 dark:border-indigo-900" : "hover:bg-muted/50"
        }`
      }
    >
      <span className="inline-flex items-center gap-2">
        {icon}
        <span>{label}</span>
      </span>
      {typeof badge === "number" && (
        <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-600 text-white">{badge}</span>
      )}
    </NavLink>
  );
}