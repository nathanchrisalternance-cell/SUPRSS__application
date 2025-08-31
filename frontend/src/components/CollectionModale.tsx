// components/CollectionModal.tsx
import { JSX, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { X, Plus, Tag } from "lucide-react";
import { CollectionFormData } from "@/types/collection";
import { collectionsApi } from "@/api/collections/collections";

interface CollectionModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCollectionCreated: (collection: any) => void;
  editingCollection?: any;
}

export default function CollectionModal({
  isOpen,
  onClose,
  onCollectionCreated,
  editingCollection,
}: CollectionModalProps): JSX.Element {
  const [isLoading, setIsLoading] = useState(false);
  const [formData, setFormData] = useState<CollectionFormData>({
    name: editingCollection?.name || "",
    description: editingCollection?.description || "",
    tags: editingCollection?.tags || [],
    visibility: editingCollection?.visibility || "private",
    color: editingCollection?.color || "#3b82f6",
    allow_public_access: editingCollection?.allow_public_access || false,
    require_approval: editingCollection?.require_approval || false,
  });
  const [newTag, setNewTag] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validation de base
    if (!formData.name.trim()) {
      alert("Le nom de la collection est obligatoire");
      return;
    }
    
    setIsLoading(true);

    try {
      let collection;
      if (editingCollection && editingCollection.id) {
        collection = await collectionsApi.updateCollection(editingCollection.id, formData);
      } else {
        collection = await collectionsApi.createCollection(formData);
      }
      onCollectionCreated(collection);
      onClose();
    } catch (error) {
      console.error("Erreur lors de la création de la collection:", error);
      
      // Gestion d'erreurs spécifiques
      if (error.response?.status === 400) {
        const errorData = error.response.data;
        let errorMessage = "Données invalides. ";
        
        // Construire un message d'erreur détaillé
        if (typeof errorData === 'object') {
          Object.keys(errorData).forEach(key => {
            errorMessage += `\n${key}: ${errorData[key].join(', ')}`;
          });
        } else {
          errorMessage += "Vérifiez les informations saisies.";
        }
        
        alert(errorMessage);
      } else if (error.response?.status === 401) {
        alert("Session expirée. Veuillez vous reconnecter.");
      } else if (error.response?.status === 403) {
        alert("Vous n'avez pas les permissions nécessaires.");
      } else {
        alert("Une erreur s'est produite lors de la création de la collection.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  const addTag = () => {
    if (newTag.trim() && !formData.tags?.includes(newTag.trim())) {
      setFormData({
        ...formData,
        tags: [...(formData.tags || []), newTag.trim()],
      });
      setNewTag("");
    }
  };

  const removeTag = (tagToRemove: string) => {
    setFormData({
      ...formData,
      tags: (formData.tags || []).filter((tag) => tag !== tagToRemove),
    });
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[600px]">
        <DialogHeader>
          <DialogTitle>
            {editingCollection ? "Modifier la collection" : "Créer une nouvelle collection"}
          </DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="name">Nom de la collection *</Label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="Ex: React & Frontend"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="description">Description</Label>
            <Textarea
              id="description"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="Décrivez le contenu de cette collection..."
              rows={3}
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="tags">Tags</Label>
            <div className="flex gap-2">
              <Input
                id="tags"
                value={newTag}
                onChange={(e) => setNewTag(e.target.value)}
                placeholder="Ajouter un tag..."
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addTag();
                  }
                }}
              />
              <Button type="button" onClick={addTag} size="icon">
                <Plus className="h-4 w-4" />
              </Button>
            </div>
            <div className="flex flex-wrap gap-2 mt-2">
              {(formData.tags || []).map((tag) => (
                <Badge key={tag} variant="secondary" className="flex items-center gap-1">
                  <Tag className="h-3 w-3" />
                  {tag}
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon"
                    className="h-4 w-4 ml-1"
                    onClick={() => removeTag(tag)}
                  >
                    <X className="h-3 w-3" />
                  </Button>
                </Badge>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="visibility">Visibilité</Label>
              <Select
                value={formData.visibility}
                onValueChange={(value: "public" | "private" | "shared") =>
                  setFormData({ ...formData, visibility: value })
                }
              >
                <SelectTrigger>
                  <SelectValue placeholder="Sélectionner la visibilité" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="private">Privée</SelectItem>
                  <SelectItem value="shared">Partagée</SelectItem>
                  <SelectItem value="public">Publique</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="color">Couleur</Label>
              <div className="flex items-center gap-2">
                <Input
                  id="color"
                  type="color"
                  value={formData.color}
                  onChange={(e) => setFormData({ ...formData, color: e.target.value })}
                  className="w-12 h-12 p-1"
                />
                <Input
                  value={formData.color}
                  onChange={(e) => setFormData({ ...formData, color: e.target.value })}
                  className="flex-1"
                  placeholder="#3b82f6"
                  pattern="^#[0-9A-Fa-f]{6}$"
                />
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="allow_public_access"
                checked={formData.allow_public_access}
                onChange={(e) =>
                  setFormData({ ...formData, allow_public_access: e.target.checked })
                }
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <Label htmlFor="allow_public_access">Autoriser l'accès public</Label>
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="require_approval"
                checked={formData.require_approval}
                onChange={(e) =>
                  setFormData({ ...formData, require_approval: e.target.checked })
                }
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <Label htmlFor="require_approval">Exiger une approbation pour rejoindre</Label>
            </div>
          </div>

          {/* Champs supplémentaires optionnels */}
          <div className="space-y-2">
            <Label htmlFor="icon">Icône (optionnel)</Label>
            <Input
              id="icon"
              value={formData.icon || ''}
              onChange={(e) => setFormData({ ...formData, icon: e.target.value })}
              placeholder="Nom de l'icône"
              maxLength={50}
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="cover_image">Image de couverture (optionnel)</Label>
            <Input
              id="cover_image"
              type="url"
              value={formData.cover_image || ''}
              onChange={(e) => setFormData({ ...formData, cover_image: e.target.value })}
              placeholder="https://example.com/image.jpg"
              maxLength={200}
            />
          </div>

          <DialogFooter>
            <Button type="button" variant="outline" onClick={onClose}>
              Annuler
            </Button>
            <Button type="submit" disabled={isLoading}>
              {isLoading ? "Création..." : editingCollection ? "Modifier" : "Créer"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}