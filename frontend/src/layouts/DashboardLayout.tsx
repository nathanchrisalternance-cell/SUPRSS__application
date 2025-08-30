import { useEffect, useState } from "react";
import { Outlet, NavLink, useNavigate } from "react-router-dom";
import {
  Menu, Bell, Sun, Moon, ChevronDown,
  LogOut, Settings, Inbox, FolderOpen, Rss, Bookmark, Users2, Plus,
  Download, Upload, MessageCircle
} from "lucide-react";

import { useSupRss } from "@/context/SupRssContext";
import { Feed, Collection } from "@/context/SupRssContext";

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
import axios from "axios"; // Ajouté pour la requête de déconnexion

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

  // Dialogs
  const [addFeedOpen, setAddFeedOpen] = useState(false);
  const [addColOpen, setAddColOpen] = useState(false);
  const [addArticleOpen, setAddArticleOpen] = useState(false);
  const [importExportOpen, setImportExportOpen] = useState(false);
  const [discussionsOpen, setDiscussionsOpen] = useState(false);

  // Handlers to build new entities from form data
  const handleAddFeed: React.FormEventHandler<HTMLFormElement> = (e) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const title = String(fd.get("title") || "");
    const url = String(fd.get("url") || "");
    const categories = String(fd.get("categories") || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const newFeed: Feed = {
      id: `feed-${Date.now()}`,
      title,
      url,
      description: String(fd.get("description") || ""),
      categories,
      updateFrequency: (String(fd.get("freq")) as Feed["updateFrequency"]) || "daily",
      status: "active",
    };
    addFeed(newFeed);
    setAddFeedOpen(false);
    e.currentTarget.reset();
  };

  const handleAddCollection: React.FormEventHandler<HTMLFormElement> = (e) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const name = String(fd.get("name") || "Nouvelle collection");
    const feedIds = String(fd.get("feedIds") || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const col: Collection = {
      id: `col-${Date.now()}`,
      name,
      members: [{ id: "u1", name: "Hope", role: "owner" }],
      feedIds,
    };
    addCollection(col);
    setAddColOpen(false);
    e.currentTarget.reset();
  };

  const handleAddArticle: React.FormEventHandler<HTMLFormElement> = (e) => {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const title = String(fd.get("title") || "");
    const url = String(fd.get("url") || "");
    const content = String(fd.get("content") || "");
    const tags = String(fd.get("tags") || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const newArticle = {
      id: `article-${Date.now()}`,
      title,
      url,
      content,
      tags,
      author: "Hope",
      publishedAt: new Date().toISOString(),
      createdAt: new Date().toISOString(),
    };

    // Ici vous pourriez ajouter la logique pour sauvegarder l'article
    // Par exemple : addArticle(newArticle) si vous avez cette fonction dans votre contexte
    console.log("Nouvel article créé:", newArticle);
    
    setAddArticleOpen(false);
    e.currentTarget.reset();
  };

  const handleImport = (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target.result;
        // Placeholder : à remplacer par une API call (e.g., POST /api/import)
        console.log("Importing:", content);
        // Exemple : addFeed/parse OPML via backend
      };
      reader.readAsText(file);
    }
  };

  const handleExport = () => {
    const exportData = {
      feeds,
      collections,
    };
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: "application/json" });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "suprss-export.json";
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const navigate = useNavigate(); // Déjà présent pour la vérification d'accès
  // Vérification de l'authentification au montage
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      navigate("/signIn");
    }
  }, [navigate]);

  // Fonction de déconnexion
  const handleLogout = async () => {
    const token = localStorage.getItem("token");
    try {
      await axios.get("http://localhost:8000/api/v1/auth/logout/", {
        headers: {
          Authorization: `Bearer ${token}`, // Envoi du token dans l'en-tête
        },
      });
      // Supprimer le token localement après succès
      localStorage.removeItem("token");
      // Rediriger vers la page de connexion
      navigate("/signIn");
    } catch (err) {
      console.log("Erreur lors de la déconnexion :", err);
      // Gérer l'erreur 401 (credentials non fournis)
      if (err.response?.status === 401) {
        localStorage.removeItem("token"); // Forcer la déconnexion
        navigate("/signIn");
      }
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-muted/40 to-background text-foreground">
      {/* Top bar */}
      <header className="sticky top-0 z-40 backdrop-blur border-b supports-[backdrop-filter]:bg-background/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center gap-3">
          <Button variant="ghost" size="icon" className="md:hidden" onClick={() => setOpenSidebar(true)} aria-label="Ouvrir le menu">
            <Menu className="h-5 w-5" />
          </Button>

          <div className="hidden md:flex items-center gap-2">
            <div className="h-8 w-8 rounded-xl bg-indigo-600 text-white grid place-items-center font-bold">S</div>
            <span className="font-semibold tracking-tight">SUPRSS</span>
          </div>

          <div className="flex-1" />

          {/* Search (contrôlée via contexte) */}
          <div className="hidden md:flex items-center w-[380px]">
            <div className="relative w-full">
              <Input
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Rechercher articles, sources, tags..."
                className="pl-8"
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" size="icon" className="hidden sm:inline-flex" aria-label="Notifications">
              <Bell className="h-4 w-4" />
            </Button>

            <Button variant="outline" size="icon" onClick={() => setDark((d) => !d)} aria-label="Basculer le thème">
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>

            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="gap-2">
                  <Avatar className="h-6 w-6">
                    <AvatarFallback>HP</AvatarFallback>
                  </Avatar>
                  <span className="hidden sm:inline">Hope</span>
                  <ChevronDown className="h-4 w-4 opacity-60" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-48">
                <DropdownMenuLabel>Mon compte</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="gap-2">
                  <Settings className="h-4 w-4" /> Paramètres
                </DropdownMenuItem>
                <DropdownMenuItem className="gap-2 text-red-600" onClick={handleLogout}>
                  <LogOut className="h-4 w-4" /> Déconnexion
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </header>

      {/* Sidebar desktop FIXE */}
      <aside
        className="hidden md:flex fixed left-0 top-16 bottom-0 w-[260px] border-r bg-background/95 supports-[backdrop-filter]:bg-background/80 backdrop-blur z-30"
        aria-label="Navigation latérale"
      >
        <div className="flex flex-col w-full h-full p-4">
          <nav className="space-y-1 overflow-y-auto pr-1">
            <SideLink to="/" icon={<Inbox className="h-4 w-4" />} label="Tableau de bord" />
            <SideLink to="/collection" icon={<FolderOpen className="h-4 w-4" />} label="Collections" badge={collections.length} />
            <SideLink to="/fluxPage" icon={<Rss className="h-4 w-4" />} label="Sources / Flux" badge={feeds.length} />
            <SideLink to="/favorites" icon={<Bookmark className="h-4 w-4" />} label="Favoris" badge={favCount} />
            <SideLink to="/shared" icon={<Users2 className="h-4 w-4" />} label="Partagés" />
            <SideLink to="/discussions" icon={<MessageCircle className="h-4 w-4" />} label="Discussions" />
            <SideLink to="/settings" icon={<Settings className="h-4 w-4" />} label="Paramètres" />
          </nav>

          <div className="mt-6 space-y-2">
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
                <form onSubmit={handleAddFeed} className="space-y-4">
                  <div className="grid gap-2">
                    <Label htmlFor="title">Nom du flux</Label>
                    <Input id="title" name="title" placeholder="Le Monde – Une" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="url">URL du flux</Label>
                    <Input id="url" name="url" type="url" placeholder="https://www.lemonde.fr/rss/une.xml" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="description">Description</Label>
                    <Textarea id="description" name="description" placeholder="Brève description (optionnel)" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="categories">Catégories (séparées par des virgules)</Label>
                    <Input id="categories" name="categories" placeholder="actualité, europe" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="freq">Fréquence de mise à jour</Label>
                    <select id="freq" name="freq" className="h-10 rounded-md border bg-background px-3">
                      <option value="1h">Toutes les heures</option>
                      <option value="6h">Toutes les 6 heures</option>
                      <option value="daily">Quotidien</option>
                    </select>
                  </div>
                  <DialogFooter>
                    <Button type="button" variant="outline" onClick={() => setAddFeedOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Ajouter</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>

            <Dialog open={addColOpen} onOpenChange={setAddColOpen}>
              <DialogTrigger asChild>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" /> Nouvelle collection
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-lg">
                <DialogHeader>
                  <DialogTitle>Créer une collection</DialogTitle>
                </DialogHeader>
                <form onSubmit={handleAddCollection} className="space-y-4">
                  <div className="grid gap-2">
                    <Label htmlFor="name">Nom</Label>
                    <Input id="name" name="name" placeholder="Veille Produit" required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="feedIds">IDs des flux à lier (séparés par des virgules)</Label>
                    <Input id="feedIds" name="feedIds" placeholder="ex: feed-hn, feed-yt-ai" />
                  </div>
                  <DialogFooter>
                    <Button type="button" variant="outline" onClick={() => setAddColOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Créer</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>

            <Dialog open={addArticleOpen} onOpenChange={setAddArticleOpen}>
              <DialogTrigger asChild>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" /> Ajouter un article
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-lg">
                <DialogHeader>
                  <DialogTitle>Ajouter un article</DialogTitle>
                </DialogHeader>
                <form onSubmit={handleAddArticle} className="space-y-4">
                  <div className="grid gap-2">
                    <Label htmlFor="article-title">Titre de l'article</Label>
                    <Input id="article-title" name="title" placeholder="Un titre captivant..." required />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="article-url">URL (optionnel)</Label>
                    <Input id="article-url" name="url" type="url" placeholder="https://example.com/article" />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="article-content">Contenu</Label>
                    <Textarea 
                      id="article-content" 
                      name="content" 
                      placeholder="Rédigez votre article ici..." 
                      className="min-h-[200px]"
                      required 
                    />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="article-tags">Tags (séparés par des virgules)</Label>
                    <Input id="article-tags" name="tags" placeholder="technologie, innovation, startup" />
                  </div>
                  <DialogFooter>
                    <Button type="button" variant="outline" onClick={() => setAddArticleOpen(false)}>Annuler</Button>
                    <Button type="submit" className="bg-indigo-600 text-white hover:bg-indigo-700">Publier</Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>
          </div>
        </div>
      </aside>

      {/* Main content (espace réservé à la sidebar fixe) */}
      <div className="md:pl-[260px]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <main className="space-y-6">
            <Outlet />
          </main>
        </div>
      </div>

      {/* Mobile sidebar drawer */}
      {openSidebar && (
        <div className="fixed inset-0 z-50 md:hidden" role="dialog" aria-modal="true">
          <div className="absolute inset-0 bg-black/40" onClick={() => setOpenSidebar(false)} />
          <div className="absolute left-0 top-0 h-full w-80 bg-background border-r p-4 flex flex-col gap-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-xl bg-indigo-600 text-white grid place-items-center font-bold">S</div>
                <span className="font-semibold tracking-tight">SUPRSS</span>
              </div>
              <Button variant="ghost" size="icon" onClick={() => setOpenSidebar(false)} aria-label="Fermer">
                ✕
              </Button>
            </div>
            <nav className="space-y-1 flex-1 overflow-y-auto">
              <SideLink to="/" icon={<Inbox className="h-4 w-4" />} label="Tableau de bord" />
              <SideLink to="/collections" icon={<FolderOpen className="h-4 w-4" />} label="Collections" badge={collections.length} />
              <SideLink to="/feeds" icon={<Rss className="h-4 w-4" />} label="Sources / Flux" badge={feeds.length} />
              <SideLink to="/favorites" icon={<Bookmark className="h-4 w-4" />} label="Favoris" badge={favCount} />
              <SideLink to="/shared" icon={<Users2 className="h-4 w-4" />} label="Partagés" />
              <SideLink to="/discussions" icon={<MessageCircle className="h-4 w-4" />} label="Discussions" />
              <SideLink to="/import-export" icon={<Download className="h-4 w-4" />} label="Import/Export" />
              <SideLink to="/settings" icon={<Settings className="h-4 w-4" />} label="Paramètres" />
            </nav>
            <div className="mt-auto grid gap-2">
              <Button className="gap-2 bg-indigo-600 text-white hover:bg-indigo-700" onClick={() => setAddFeedOpen(true)}>
                <Plus className="h-4 w-4" /> Ajouter un flux
              </Button>
              <Button variant="outline" className="gap-2" onClick={() => setAddColOpen(true)}>
                <Plus className="h-4 w-4" /> Nouvelle collection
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

function SideLink({
  to, icon, label, badge,
}: { to: string; icon: React.ReactNode; label: string; badge?: number }) {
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