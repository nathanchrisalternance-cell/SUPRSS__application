// components/CollectionMembersModal.tsx
import { JSX, useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
  DialogDescription,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { User, Mail, X, Crown, Shield, User as UserIcon, Eye, Users, Clock } from "lucide-react";
import { collectionsApi } from "@/api/collections/collections";

interface CollectionMembersModalProps {
  isOpen: boolean;
  onClose: () => void;
  collection: any;
  onUpdate: () => void;
}

interface Invitation {
  id: string;
  email: string;
  proposed_role: string;
  status: string;
  created_at: string;
  is_expired: boolean;
}

export default function CollectionMembersModal({
  isOpen,
  onClose,
  collection,
  onUpdate,
}: CollectionMembersModalProps): JSX.Element {
  const [members, setMembers] = useState<any[]>([]);
  const [invitations, setInvitations] = useState<Invitation[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("member");

  useEffect(() => {
    if (isOpen && collection) {
      loadMembersData();
    }
  }, [isOpen, collection]);

  const loadMembersData = async () => {
    try {
      setIsLoading(true);
      const [membersData, invitationsData] = await Promise.all([
        collectionsApi.getCollectionMembers(collection.id),
        collectionsApi.getCollectionInvitations(collection.id)
      ]);
      setMembers(membersData);
      setInvitations(invitationsData);
    } catch (error) {
      console.error('Error loading members data:', error);
      // En cas d'erreur, initialiser avec des tableaux vides
      setMembers([]);
      setInvitations([]);
    } finally {
      setIsLoading(false);
    }
  };

const handleInvite = async () => {
  if (!inviteEmail.trim()) {
    alert("Veuillez entrer une adresse email valide");
    return;
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(inviteEmail)) {
    alert("Veuillez entrer une adresse email valide");
    return;
  }

  try {
    setIsLoading(true);
    await collectionsApi.inviteToCollection(collection.id, inviteEmail, inviteRole);
    setInviteEmail("");
    setInviteRole("member");
    await loadMembersData();
    alert("Invitation envoyée avec succès !");
  } catch (error: any) {
    console.error('Error inviting user:', error);

    const resp = error?.response?.data;
    if (resp) {
      // Cas fréquent : backend renvoie { non_field_errors: [...] } ou { email: [...] }
      if (Array.isArray(resp.non_field_errors) && resp.non_field_errors.length) {
        alert(resp.non_field_errors.join("\n"));
      } else if (resp.email) {
        const e = Array.isArray(resp.email) ? resp.email.join(", ") : resp.email;
        alert(`Problème avec l'email : ${e}`);
      } else if (resp.user || resp.user_id) {
        alert(`Problème utilisateur : ${JSON.stringify(resp.user || resp.user_id)}`);
      } else {
        // fallback
        alert("Erreur lors de l'invitation :\n" + JSON.stringify(resp));
      }
    } else if (error.response?.status === 500) {
      alert("Erreur serveur. Veuillez contacter l'administrateur.");
    } else {
      alert("Erreur réseau. Vérifiez votre connexion.");
    }
  } finally {
    setIsLoading(false);
  }
};


  const handleRemoveMember = async (memberId: string) => {
    if (!confirm("Êtes-vous sûr de vouloir retirer ce membre ?")) return;
    
    try {
      await collectionsApi.removeMember(collection.id, memberId);
      await loadMembersData();
      onUpdate();
      alert("Membre retiré avec succès");
    } catch (error) {
      console.error('Error removing member:', error);
      alert("Erreur lors du retrait du membre");
    }
  };

  const handleCancelInvitation = async (invitationId: string) => {
    if (!confirm("Êtes-vous sûr de vouloir annuler cette invitation ?")) return;
    
    try {
      await collectionsApi.cancelInvitation(invitationId);
      await loadMembersData();
      alert("Invitation annulée avec succès");
    } catch (error) {
      console.error('Error canceling invitation:', error);
      alert("Erreur lors de l'annulation de l'invitation");
    }
  };

  const handleLeaveCollection = async () => {
    if (!confirm("Êtes-vous sûr de vouloir quitter cette collection ?")) return;
    
    try {
      await collectionsApi.leaveCollection(collection.id);
      onClose();
      onUpdate();
      alert("Vous avez quitté la collection avec succès");
    } catch (error) {
      console.error('Error leaving collection:', error);
      alert("Erreur lors de la sortie de la collection");
    }
  };

  const getRoleIcon = (role: string) => {
    switch (role) {
      case 'owner': return <Crown className="w-4 h-4 text-yellow-500" />;
      case 'admin': return <Shield className="w-4 h-4 text-blue-500" />;
      case 'viewer': return <Eye className="w-4 h-4 text-gray-500" />;
      default: return <UserIcon className="w-4 h-4 text-green-500" />;
    }
  };

  const getRoleLabel = (role: string) => {
    switch (role) {
      case 'owner': return 'Propriétaire';
      case 'admin': return 'Administrateur';
      case 'viewer': return 'Lecteur';
      default: return 'Membre';
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'pending': return 'En attente';
      case 'accepted': return 'Acceptée';
      case 'rejected': return 'Refusée';
      case 'canceled': return 'Annulée';
      case 'expired': return 'Expirée';
      default: return status;
    }
  };

  const isCurrentUserOwner = collection.is_owner;

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[600px]">
        <DialogHeader>
          <DialogTitle>
            <Users className="w-5 h-5 inline mr-2" />
            Membres de "{collection.name}"
          </DialogTitle>
          <DialogDescription>
            Gérer les membres et invitations de cette collection
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Section d'invitation */}
          {isCurrentUserOwner && (
            <div className="space-y-4 p-4 bg-gray-50 rounded-lg">
              <h3 className="font-semibold">Inviter un membre</h3>
              <div className="flex gap-2">
                <div className="flex-1 space-y-2">
                  <Label htmlFor="invite-email">Email *</Label>
                  <Input
                    id="invite-email"
                    type="email"
                    value={inviteEmail}
                    onChange={(e) => setInviteEmail(e.target.value)}
                    placeholder="email@exemple.com"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="invite-role">Rôle</Label>
                  <Select value={inviteRole} onValueChange={setInviteRole}>
                    <SelectTrigger className="w-32">
                      <SelectValue placeholder="Rôle" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="member">Membre</SelectItem>
                      <SelectItem value="admin">Admin</SelectItem>
                      <SelectItem value="viewer">Lecteur</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="flex items-end">
                  <Button onClick={handleInvite} disabled={isLoading}>
                    <Mail className="w-4 h-4 mr-2" />
                    Inviter
                  </Button>
                </div>
              </div>
            </div>
          )}

          {/* Liste des membres */}
          <div className="space-y-3">
            <h3 className="font-semibold">Membres ({members.length})</h3>
            {isLoading ? (
              <p className="text-center text-gray-500">Chargement...</p>
            ) : members.length > 0 ? (
              members.map((member) => (
                <div key={member.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    <User className="w-8 h-8 bg-gray-200 p-1 rounded-full" />
                    <div>
                      <p className="font-medium">{member.user_username || member.user_email}</p>
                      <p className="text-sm text-gray-500">{member.user_email}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="flex items-center gap-1 text-sm">
                      {getRoleIcon(member.role)}
                      <span>{getRoleLabel(member.role)}</span>
                    </div>
                    {isCurrentUserOwner && member.role !== 'owner' && (
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleRemoveMember(member.id)}
                        title="Retirer"
                      >
                        <X className="w-4 h-4" />
                      </Button>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <p className="text-center text-gray-500">Aucun membre</p>
            )}
          </div>

          {/* Invitations en attente */}
          {invitations.length > 0 && (
            <div className="space-y-3">
              <h3 className="font-semibold">Invitations ({invitations.length})</h3>
              {invitations.map((invitation) => (
                <div key={invitation.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    <Clock className="w-8 h-8 bg-gray-200 p-1 rounded-full" />
                    <div>
                      <p className="font-medium">{invitation.email}</p>
                      <p className="text-sm text-gray-500">
                        {getStatusLabel(invitation.status)}
                        {invitation.is_expired && " - Expirée"}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm">{getRoleLabel(invitation.proposed_role)}</span>
                    {isCurrentUserOwner && invitation.status === 'pending' && !invitation.is_expired && (
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleCancelInvitation(invitation.id)}
                        title="Annuler"
                      >
                        <X className="w-4 h-4" />
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Bouton pour quitter la collection (si pas owner) */}
          {!isCurrentUserOwner && (
            <div className="p-4 bg-red-50 rounded-lg">
              <h3 className="font-semibold text-red-800 mb-2">Quitter la collection</h3>
              <p className="text-sm text-red-600 mb-3">
                Vous ne serez plus membre de cette collection.
              </p>
              <Button variant="destructive" onClick={handleLeaveCollection}>
                Quitter la collection
              </Button>
            </div>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={onClose}>
            Fermer
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}