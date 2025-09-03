import { useEffect, useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tag, Loader2, PlusCircle, Edit } from "lucide-react";
import { categoriesApi, FeedCategory } from "@/api/category";
import api from "@/api/index";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

interface CategoryPageProps {
  currentUserId: string;
  currentUsername: string;
}

export default function CategoryPage({
  currentUserId,
  currentUsername,
}: CategoryPageProps) {
  const [categories, setCategories] = useState<FeedCategory[]>([]);
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    color: "#000000",
    icon: "",
  });
  const [editFormData, setEditFormData] = useState<Partial<FeedCategory>>({});
  const [editingCategoryId, setEditingCategoryId] = useState<string | null>(
    null
  );
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isFetching, setIsFetching] = useState<boolean>(true);
  const [isEditOpen, setIsEditOpen] = useState<boolean>(false);

  // Charger les catégories
  useEffect(() => {
    const loadCategories = async () => {
      try {
        setIsFetching(true);
        const data = await categoriesApi.getCategories(api);
        setCategories(data);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setIsFetching(false);
      }
    };
    loadCategories();
  }, [currentUserId, currentUsername]);

  // Créer
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setIsLoading(true);

    try {
      const newCategory = await categoriesApi.createCategory(api, {
        name: formData.name,
        description: formData.description || undefined,
        color: formData.color || undefined,
        icon: formData.icon || undefined,
      });

      setCategories((prev) => [...prev, newCategory]);
      setSuccess("✅ Catégorie ajoutée avec succès !");
      setFormData({ name: "", description: "", color: "#000000", icon: "" });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  // Mettre à jour
  const handleUpdateSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingCategoryId) return;

    setError(null);
    setSuccess(null);
    setIsLoading(true);

    try {
      const categoryToUpdate = categories.find(
        (cat) => cat.id === editingCategoryId
      );
      if (
        !categoryToUpdate ||
        (categoryToUpdate.created_by !== currentUserId &&
          categoryToUpdate.created_by_username !== currentUsername)
      ) {
        throw new Error(
          "🚫 Vous n'avez pas la permission de modifier cette catégorie."
        );
      }

      const updatedCategory = await categoriesApi.updateCategory(
        api,
        editingCategoryId,
        {
          name: editFormData.name || categoryToUpdate.name,
          description: editFormData.description || categoryToUpdate.description,
          color: editFormData.color || categoryToUpdate.color,
          icon: editFormData.icon || categoryToUpdate.icon,
        }
      );

      setCategories((prev) =>
        prev.map((cat) =>
          cat.id === editingCategoryId ? updatedCategory : cat
        )
      );
      setSuccess("✅ Catégorie mise à jour avec succès !");
      setEditingCategoryId(null);
      setEditFormData({});
      setIsEditOpen(false);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  // Input change
  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
    isEdit: boolean = false
  ) => {
    const { name, value } = e.target;
    if (isEdit) {
      setEditFormData((prev) => ({ ...prev, [name]: value }));
    } else {
      setFormData((prev) => ({ ...prev, [name]: value }));
    }
  };

  // Ouvrir édition
  const openEditDialog = (category: FeedCategory) => {
    if (
      category.created_by !== currentUserId &&
      category.created_by_username !== currentUsername
    ) {
      setError("🚫 Vous n'avez pas la permission de modifier cette catégorie.");
      return;
    }
    setEditFormData({
      name: category.name,
      description: category.description || "",
      color: category.color || "#000000",
      icon: category.icon || "",
    });
    setEditingCategoryId(category.id);
    setIsEditOpen(true);
  };

  // Supprimer
  const handleDeleteCategory = async (id: string) => {
    try {
      setError(null);
      setSuccess(null);
      await categoriesApi.deleteCategory(api, id);
      setCategories((prev) => prev.filter((cat) => cat.id !== id));
      setSuccess("✅ Catégorie supprimée avec succès !");
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* En-tête */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold">Mes Catégories</h1>
          <p className="text-sm text-gray-500">
            Gérez vos propres catégories pour organiser vos flux RSS.
          </p>
        </div>
        <Dialog>
          <DialogTrigger asChild>
            <Button className="flex items-center gap-2">
              <PlusCircle className="h-4 w-4" />
              Nouvelle Catégorie
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-md">
            <DialogHeader>
              <DialogTitle>Ajouter une nouvelle catégorie</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4">
              <Input
                name="name"
                value={formData.name}
                onChange={handleInputChange}
                placeholder="Nom"
                required
              />
              <Textarea
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                placeholder="Description"
              />
              <div className="flex items-center gap-2">
                <label className="text-sm text-gray-600">Couleur :</label>
                <Input
                  type="color"
                  name="color"
                  value={formData.color}
                  onChange={handleInputChange}
                  className="w-16 h-10 p-0 border-none"
                />
              </div>
              <Input
                name="icon"
                value={formData.icon}
                onChange={handleInputChange}
                placeholder="URL de l’icône (optionnel)"
              />
              <Button type="submit" disabled={isLoading}>
                {isLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Tag className="h-4 w-4" />
                )}
                Ajouter
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Liste */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {isFetching ? (
          <p>Chargement...</p>
        ) : categories.length > 0 ? (
          categories.map((category) => (
            <Card
              key={category.id}
              className="overflow-hidden shadow-md py-8"
              style={{ borderTop: `6px solid${category.color || "#000"}` }}
            >
              <CardContent className="p-4 space-y-2">
                <div className="flex justify-between items-start">
                  <h3 className="font-semibold text-lg">{category.name}</h3>
                  {category.icon && (
                    <img
                      src={category.icon}
                      alt="Icône"
                      className="w-6 h-6 opacity-70"
                    />
                  )}
                </div>
                <p className="text-sm text-gray-600">{category.description}</p>
                <div className="flex gap-2 mt-3">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => openEditDialog(category)}
                  >
                    <Edit className="h-4 w-4 mr-1" />
                    Modifier
                  </Button>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() =>
                      confirm("Supprimer ?") &&
                      handleDeleteCategory(category.id)
                    }
                  >
                    🗑️ Supprimer
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))
        ) : (
          <p>Aucune catégorie.</p>
        )}
      </div>

      {/* ✅ Dialog unique d’édition */}
      <Dialog open={isEditOpen} onOpenChange={setIsEditOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Modifier la catégorie</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleUpdateSubmit} className="space-y-4">
            <Input
              name="name"
              value={editFormData.name || ""}
              onChange={(e) => handleInputChange(e, true)}
              required
            />
            <Textarea
              name="description"
              value={editFormData.description || ""}
              onChange={(e) => handleInputChange(e, true)}
            />
            <div className="flex items-center gap-2">
              <label className="text-sm text-gray-600">Couleur :</label>
              <Input
                type="color"
                name="color"
                value={editFormData.color || "#000000"}
                onChange={(e) => handleInputChange(e, true)}
                className="w-16 h-10 p-0 border-none"
              />
            </div>
            <Input
              name="icon"
              value={editFormData.icon || ""}
              onChange={(e) => handleInputChange(e, true)}
              placeholder="URL de l’icône"
            />
            <Button type="submit" disabled={isLoading}>
              {isLoading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Tag className="h-4 w-4" />
              )}
              Mettre à jour
            </Button>
          </form>
        </DialogContent>
      </Dialog>

      {success && <p className="text-green-600">{success}</p>}
      {error && <p className="text-red-600">{error}</p>}
    </div>
  );
}
