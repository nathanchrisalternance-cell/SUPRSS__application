import { useSupRss } from "@/context/SupRssContext";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

// Fallback si Alert n'est pas disponible (remplace par ton composant Alert une fois installé)
const Alert = ({ variant = "default", children }) => (
  <div className={`p-4 rounded-md ${variant === "destructive" ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"}`}>
    {children}
  </div>
);
const AlertDescription = ({ children }) => <p>{children}</p>;

export default function ImportExport() {
  const { feeds, collections, addFeed, addCollection } = useSupRss();
  const [message, setMessage] = useState({ type: "", text: "" });

  const handleImport = (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target.result;
        try {
          const data = JSON.parse(content);
          if (data.feeds && Array.isArray(data.feeds)) {
            data.feeds.forEach((feed) => addFeed(feed));
          }
          if (data.collections && Array.isArray(data.collections)) {
            data.collections.forEach((col) => addCollection(col));
          }
          setMessage({ type: "success", text: "Importation simulée réussie avec données mock !" });
        } catch (error) {
          setMessage({ type: "error", text: "Erreur lors de l'importation : format invalide." });
          console.error("Import error:", error);
        }
      };
      reader.readAsText(file);
    }
    // À remplacer par backend : fetch('/api/import', { method: 'POST', body: formData })
    //   .then(res => res.json())
    //   .then(data => { data.feeds.forEach(addFeed); data.collections.forEach(addCollection); })
    //   .then(() => setMessage({ type: "success", text: "Importation réussie !" }))
    //   .catch(err => setMessage({ type: "error", text: "Erreur backend." }));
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
    a.download = `suprss-export-${new Date().toISOString().split("T")[0]}.json`;
    a.click();
    window.URL.revokeObjectURL(url);
    setMessage({ type: "success", text: "Export simulé réussi (fichier JSON généré) !" });
    // À remplacer par backend : fetch('/api/export')
    //   .then(res => res.blob())
    //   .then(blob => {
    //     const url = window.URL.createObjectURL(blob);
    //     const a = document.createElement("a");
    //     a.href = url;
    //     a.download = `suprss-export-${new Date().toISOString().split("T")[0]}.json`;
    //     a.click();
    //     window.URL.revokeObjectURL(url);
    //   })
    //   .then(() => setMessage({ type: "success", text: "Export réussi !" }))
    //   .catch(err => setMessage({ type: "error", text: "Erreur backend." }));
  };

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Import/Export</h1>
      <div className="space-y-6">
        {message.text && (
          <Alert variant={message.type === "success" ? "default" : "destructive"}>
            <AlertDescription>{message.text}</AlertDescription>
          </Alert>
        )}
        <div className="space-y-2">
          <Label>Importer un fichier</Label>
          <Input type="file" accept=".json" onChange={handleImport} />
          <p className="text-sm text-muted-foreground">Utilisez un fichier JSON mock (exemple : mock-export.json). Formats supportés : JSON (OPML/CSV à ajouter plus tard).</p>
        </div>
        <div className="space-y-2">
          <Label>Exporter</Label>
          <Button onClick={handleExport} className="w-full bg-indigo-600 text-white hover:bg-indigo-700">
            Télécharger l'export (JSON)
          </Button>
          <p className="text-sm text-muted-foreground">Exporte vos flux et collections actuels (simulation mock).</p>
        </div>
      </div>
    </div>
  );
}