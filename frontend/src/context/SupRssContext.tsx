import { createContext, useContext, useMemo, useState } from "react";

// ---------- Types ----------
export type Article = {
  id: string;
  title: string;
  source: string; // feed title
  sourceId: string;
  publishedAt: string; // ISO date
  author?: string;
  excerpt?: string;
  url: string;
  read: boolean;
  favorite: boolean;
  tags: string[];
};

export type Feed = {
  id: string;
  title: string;
  url: string;
  description?: string;
  categories: string[];
  updateFrequency: "1h" | "6h" | "daily";
  status: "active" | "inactive";
};

export type Collection = {
  id: string;
  name: string;
  members: { id: string; name: string; role: "owner" | "editor" | "viewer" }[];
  feedIds: string[];
};

// ---------- Mock Data (replace with API calls) ----------
const today = new Date();
const daysAgo = (n: number) =>
  new Date(today.getTime() - n * 24 * 60 * 60 * 1000).toISOString();

const MOCK_FEEDS: Feed[] = [
  {
    id: "feed-lemonde",
    title: "Le Monde – Une",
    url: "https://www.lemonde.fr/rss/une.xml",
    description: "Le Monde – Actualités",
    categories: ["actualité", "france"],
    updateFrequency: "6h",
    status: "active",
  },
  {
    id: "feed-hn",
    title: "Hacker News",
    url: "https://news.ycombinator.com/rss",
    description: "Top news in tech",
    categories: ["tech", "dev"],
    updateFrequency: "1h",
    status: "active",
  },
  {
    id: "feed-yt-ai",
    title: "YouTube – AI Channel",
    url: "https://www.youtube.com/feeds/videos.xml?channel_id=UCH6ppHEvV3_WIXEwmhv9HEg",
    description: "AI talks & videos",
    categories: ["ai", "video"],
    updateFrequency: "daily",
    status: "active",
  },
];

const MOCK_COLLECTIONS: Collection[] = [
  {
    id: "col-core",
    name: "Veille Équipe Core",
    members: [
      { id: "u1", name: "Hope", role: "owner" },
      { id: "u2", name: "Nora", role: "editor" },
      { id: "u3", name: "Sam", role: "viewer" },
    ],
    feedIds: ["feed-hn", "feed-yt-ai"],
  },
  {
    id: "col-market",
    name: "Watch Marché FR",
    members: [
      { id: "u1", name: "Hope", role: "owner" },
      { id: "u4", name: "Ibrahim", role: "editor" },
    ],
    feedIds: ["feed-lemonde"],
  },
];

const MOCK_ARTICLES: Article[] = [
  {
    id: "a1",
    title: "AI beats SOTA on long-context reasoning",
    source: "Hacker News",
    sourceId: "feed-hn",
    publishedAt: daysAgo(0),
    author: "Jane Q.",
    excerpt: "A new open approach improves long-context tasks...",
    url: "https://news.ycombinator.com/item?id=123",
    read: false,
    favorite: true,
    tags: ["ai", "research"],
  },
  {
    id: "a2",
    title: "Élections : ce qu’il faut retenir",
    source: "Le Monde – Une",
    sourceId: "feed-lemonde",
    publishedAt: daysAgo(1),
    author: "Rédaction",
    excerpt: "Les points essentiels à retenir de la journée...",
    url: "https://www.lemonde.fr/une/article/xyz",
    read: false,
    favorite: false,
    tags: ["actualité"],
  },
  {
    id: "a3",
    title: "Transformers in 100 lines",
    source: "Hacker News",
    sourceId: "feed-hn",
    publishedAt: daysAgo(2),
    author: "Mike Dev",
    excerpt: "Minimal transformer implementation explained...",
    url: "https://news.ycombinator.com/item?id=456",
    read: true,
    favorite: false,
    tags: ["dev", "ml"],
  },
  {
    id: "a4",
    title: "New AI video released",
    source: "YouTube – AI Channel",
    sourceId: "feed-yt-ai",
    publishedAt: daysAgo(0),
    author: "AI Channel",
    excerpt: "Highlights from the latest video on reasoning...",
    url: "https://youtube.com/watch?v=abc",
    read: false,
    favorite: false,
    tags: ["video", "ai"],
  },
];

// ---------- Context ----------
type StatusFilter = "all" | "unread" | "read";

type SupRssStore = {
  // Data
  articles: Article[];
  feeds: Feed[];
  collections: Collection[];
  setArticles: React.Dispatch<React.SetStateAction<Article[]>>;
  // Filters (centralisés pour que le header puisse chercher)
  q: string;
  setQ: (v: string) => void;
  source: string | "all";
  setSource: (v: string | "all") => void;
  status: StatusFilter;
  setStatus: (v: StatusFilter) => void;
  onlyFav: boolean;
  setOnlyFav: (v: boolean) => void;
  activeTag: string | null;
  setActiveTag: (v: string | null) => void;

  // Derived
  allTags: string[];
  filteredArticles: Article[];
  unreadCount: number;
  favCount: number;

  // Actions
  toggleRead: (id: string) => void;
  toggleFav: (id: string) => void;
  addFeed: (feed: Feed) => void;
  addCollection: (col: Collection) => void;
};

const SupRssContext = createContext<SupRssStore | null>(null);

export function SupRssProvider({ children }: { children: React.ReactNode }) {
  // Data
  const [articles, setArticles] = useState<Article[]>(MOCK_ARTICLES);
  const [feeds, setFeeds] = useState<Feed[]>(MOCK_FEEDS);
  const [collections, setCollections] = useState<Collection[]>(MOCK_COLLECTIONS);

  // Filters
  const [q, setQ] = useState("");
  const [source, setSource] = useState<string | "all">("all");
  const [status, setStatus] = useState<StatusFilter>("all");
  const [onlyFav, setOnlyFav] = useState(false);
  const [activeTag, setActiveTag] = useState<string | null>(null);

  // Derived
  const allTags = useMemo(() => {
    const s = new Set<string>();
    articles.forEach((a) => a.tags.forEach((t) => s.add(t)));
    return Array.from(s).sort();
  }, [articles]);

  const filteredArticles = useMemo(() => {
    return articles.filter((a) => {
      if (source !== "all" && a.sourceId !== source) return false;
      if (status !== "all" && (status === "unread" ? a.read : !a.read)) return false;
      if (onlyFav && !a.favorite) return false;
      if (activeTag && !a.tags.includes(activeTag)) return false;
      if (q.trim()) {
        const qq = q.toLowerCase();
        const hay = `${a.title} ${a.excerpt ?? ""} ${a.source} ${a.author ?? ""}`.toLowerCase();
        if (!hay.includes(qq)) return false;
      }
      return true;
    });
  }, [articles, source, status, onlyFav, activeTag, q]);

  const unreadCount = useMemo(() => articles.filter((a) => !a.read).length, [articles]);
  const favCount = useMemo(() => articles.filter((a) => a.favorite).length, [articles]);

  // Actions
  const toggleRead = (id: string) =>
    setArticles((prev) => prev.map((a) => (a.id === id ? { ...a, read: !a.read } : a)));

  const toggleFav = (id: string) =>
    setArticles((prev) => prev.map((a) => (a.id === id ? { ...a, favorite: !a.favorite } : a)));

  const addFeed = (feed: Feed) => setFeeds((p) => [feed, ...p]);

  const addCollection = (col: Collection) => setCollections((p) => [col, ...p]);

  const value: SupRssStore = {
    articles,
    feeds,
    collections,
    setArticles,
    q,
    setQ,
    source,
    setSource,
    status,
    setStatus,
    onlyFav,
    setOnlyFav,
    activeTag,
    setActiveTag,
    allTags,
    filteredArticles,
    unreadCount,
    favCount,
    toggleRead,
    toggleFav,
    addFeed,
    addCollection,
  };

  return <SupRssContext.Provider value={value}>{children}</SupRssContext.Provider>;
}

export function useSupRss() {
  const ctx = useContext(SupRssContext);
  if (!ctx) throw new Error("useSupRss must be used within SupRssProvider");
  return ctx;
}
