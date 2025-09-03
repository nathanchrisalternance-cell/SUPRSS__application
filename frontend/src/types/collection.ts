// types/collection.ts
export interface Collection {
  id?: string;
  name: string;
  slug?: string;
  description: string;
  tags?: string[];
  favorite?: boolean;
  itemsCount?: number;
  visibility: 'public' | 'private' | 'shared';
  is_active?: boolean;
  allow_public_access?: boolean;
  require_approval?: boolean;
  color?: string;
  icon?: string;
  cover_image?: string;
  created_by?: string;
  created_by_username?: string;
  feeds_count?: number;
  articles_count?: number;
  members_count?: number;
  last_activity?: string;
  created_at?: string;
  updated_at?: string;
  is_owner?: boolean;
  is_member?: boolean;
  user_permissions?: string;
  user_role?: 'owner' | 'admin' | 'member' | 'viewer';
}

export interface Article {
  id: number;
  title: string;
  source: string;
  tags: string[];
  favorite: boolean;
  read: boolean;
  link?: string;
}

export interface CollectionFormData {
  name: string;
  slug?: string;
  description: string;
  tags?: string[];
  visibility: 'public' | 'private' | 'shared';
  color?: string;
  icon?: string;
  cover_image?: string;
  allow_public_access?: boolean;
  require_approval?: boolean;
}

export interface CollectionMember {
  id: string;
  user: string;
  user_username: string;
  user_email: string;
  collection: string;
  role: 'owner' | 'admin' | 'member' | 'viewer';
  joined_at: string;
  permissions: string[];
}

export interface CollectionInvitation {
  id: string;
  collection: string;
  invited_by: string;
  invited_by_username: string;
  email: string;
  token: string;
  status: 'pending' | 'accepted' | 'declined' | 'expired';
  role: 'admin' | 'member' | 'viewer';
  expires_at: string;
  created_at: string;
}