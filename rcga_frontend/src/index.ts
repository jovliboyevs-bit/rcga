// ─── User ────────────────────────────────────────────────────────────────────
export type UserRole =
  | 'admin'
  | 'researcher'
  | 'student'
  | 'farmer'
  | 'ministry'
  | 'private_sector'
  | 'development_partner'
  | 'university'
  | 'user'

export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  organization: string
  country: string
  bio: string
  avatar: string | null
  role: UserRole
  created_at: string
}

export interface AuthTokens {
  access: string
  refresh: string
  user: User
}

// ─── Multilingual ─────────────────────────────────────────────────────────────
export interface MultiLang {
  en: string
  ru?: string
  uz?: string
}

// ─── Publication ─────────────────────────────────────────────────────────────
export type ResourceType =
  | 'paper'
  | 'policy'
  | 'guideline'
  | 'training'
  | 'case_study'
  | 'report'
  | 'video'
  | 'other'

export type PublicationStatus = 'draft' | 'pending' | 'published' | 'rejected'

export interface Category {
  id: string
  name: MultiLang
  slug: string
}

export interface Publication {
  id: string
  title: MultiLang
  description: MultiLang
  resource_type: ResourceType
  category_name: MultiLang
  author_name: string
  thumbnail: string | null
  status: PublicationStatus
  downloads_count: number
  views_count: number
  created_at: string
  published_at: string | null
  file_url?: string | null
  external_url?: string
  tags?: string[]
  language?: string
}

// ─── Event ───────────────────────────────────────────────────────────────────
export type EventType = 'conference' | 'webinar' | 'training' | 'workshop' | 'other'

export interface Event {
  id: string
  title: MultiLang
  description: MultiLang
  event_type: EventType
  event_date: string
  end_date: string | null
  is_online: boolean
  online_link: string
  location: MultiLang
  max_participants: number | null
  is_published: boolean
  registered_count: number
  is_full: boolean
}

// ─── News ────────────────────────────────────────────────────────────────────
export type NewsType = 'news' | 'announcement' | 'press' | 'blog'
export type NewsStatus = 'draft' | 'published' | 'archived'

export interface News {
  id: string
  title: MultiLang
  excerpt: MultiLang
  body: MultiLang
  news_type: NewsType
  status: NewsStatus
  cover_image: string | null
  author_name: string
  slug: string
  published_at: string | null
  is_featured: boolean
  views_count: number
}

// ─── Institution ─────────────────────────────────────────────────────────────
export interface Country {
  id: string
  name: MultiLang
  code: string
  flag: string | null
}

export interface Institution {
  id: string
  name: MultiLang
  description: MultiLang
  short_name: string
  institution_type: string
  country: Country
  city: MultiLang
  website: string
  email: string
  logo: string | null
  is_active: boolean
  is_featured: boolean
  members_count: number
}

// ─── Stats ───────────────────────────────────────────────────────────────────
export interface PublicStats {
  users_count: number
  publications_count: number
  institutions_count: number
  countries_count: number
  events_count: number
  downloads_total: number
}

// ─── Pagination ──────────────────────────────────────────────────────────────
export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

// ─── Search ──────────────────────────────────────────────────────────────────
export interface SearchResults {
  query: string
  lang: string
  total_results: number
  results: {
    publications?: { count: number; items: Publication[] }
    events?: { count: number; items: Event[] }
    news?: { count: number; items: News[] }
    institutions?: { count: number; items: Institution[] }
  }
}