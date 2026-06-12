export interface AuthTokens {
  access_token: string
  refresh_token: string
  expires_in?: number
}

export interface LoginResponse extends AuthTokens {
  user_id: string
  email: string
  roles: string[]
}

export interface SignupResponse {
  user_id: string
  email: string
  message?: string
}

export interface JwtPayload {
  sub: string
  tenant_id?: string
  email?: string
  roles?: string[]
  permissions?: string[]
  exp: number
}

export interface UserProfile {
  id: string
  email: string
  full_name?: string
  name?: string
  is_verified?: boolean
  default_tenant_id?: string
  created_at?: string
}

export interface Tenant {
  id: string
  name: string
  owner_id?: string
  created_at?: string
}

export interface TenantMember {
  id: string
  tenant_id: string
  user_id: string
  role: string
}

export interface RBACInfo {
  tenant_id: string
  user_id: string
  role: string
  permissions: string[]
}

export interface Collection {
  id: string
  name: string
  description?: string
  tenant_id?: string
  created_at?: string
}

export interface Document {
  id: string
  title: string
  filename: string
  mime_type?: string
  file_size?: number
  status: 'pending' | 'parsed' | 'indexed' | 'failed'
  enabled: boolean
  collection_id?: string
  tenant_id?: string
  created_at?: string
}

export interface DocumentUploadResponse {
  document: Document
}

export interface ChatSession {
  id: string
  title?: string
  tenant_id?: string
  user_id?: string
  created_at?: string
}

export interface ChatMessage {
  id?: string
  role: 'user' | 'assistant' | 'system'
  content: string
  created_at?: string
}

export interface Notification {
  id: string
  type?: string
  title?: string
  body?: string
  is_read?: boolean
  created_at?: string
}

export interface EmbedResponse {
  chunk_id: string
  embedding?: number[]
}

export interface RetrieveResult {
  chunk_id: string
  text: string
  score?: number
  document_id?: string
}

export interface RetrieveResponse {
  results: RetrieveResult[]
}

export interface RoleInfo {
  roles: string[]
}

export interface PermissionInfo {
  permissions: string[]
}
