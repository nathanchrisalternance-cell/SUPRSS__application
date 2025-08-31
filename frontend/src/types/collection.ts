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