export type UserRole = "user" | "developer" | "admin";
export type ModelCategory = "nlp" | "vision" | "audio" | "multimodal" | "code" | "data" | "other";
export type ModelStatus = "pending" | "approved" | "rejected" | "draft";
export type PurchaseStatus = "pending" | "completed" | "failed" | "refunded";

export interface User {
  id: string;
  email: string;
  username: string;
  full_name?: string;
  role: UserRole;
  is_active: boolean;
  is_verified: boolean;
  avatar_url?: string;
  bio?: string;
  company?: string;
  website?: string;
  created_at: string;
}

export interface Developer {
  id: string;
  username: string;
  full_name?: string;
  avatar_url?: string;
}

// Model parameter definitions (developer-defined options like voice, language, etc.)
export interface ModelParamOption {
  value: string;
  label: string;
}

export interface ModelParam {
  name: string;
  label: string;
  type: "select" | "number" | "text" | "boolean";
  options?: ModelParamOption[];   // for "select" type
  default?: string | number | boolean;
  description?: string;
  min?: number;                   // for "number" type
  max?: number;                   // for "number" type
  step?: number;                  // for "number" type
}

export interface AIModel {
  id: string;
  name: string;
  slug: string;
  short_description: string;
  description?: string;
  category: ModelCategory;
  tags: string[];
  price: number;
  is_featured: boolean;
  thumbnail_url?: string;
  demo_url?: string;
  example_input?: string;
  example_output?: string;
  tech_stack: string[];
  input_types: string[];
  output_types: string[];
  model_params: ModelParam[];
  license_type: string;
  version: string;
  free_trial_limit: number;
  total_downloads: number;
  average_rating: number;
  rating_count: number;
  total_revenue: number;
  status: ModelStatus;
  docker_image_tag?: string;
  developer: Developer;
  created_at: string;
  updated_at: string;
}

export interface Purchase {
  id: string;
  amount: number;
  currency: string;
  status: PurchaseStatus;
  license_key?: string;
  created_at: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  user: User;
}

export interface PlatformStats {
  total_users: number;
  total_models: number;
  pending_models: number;
  approved_models: number;
  total_revenue: number;
}

export type ReportReason = "spam" | "inappropriate" | "copyright" | "malware" | "misleading" | "other";
export type ReportStatus = "pending" | "reviewed" | "resolved" | "dismissed";

export interface Report {
  id: string;
  reason: ReportReason;
  description?: string;
  status: ReportStatus;
  admin_note?: string;
  reporter_id: string;
  reporter_name?: string;
  model_id?: string;
  model_name?: string;
  reported_user_id?: string;
  reported_user_name?: string;
  created_at: string;
  resolved_at?: string;
}

export interface AdminPurchase {
  id: string;
  amount: number;
  currency: string;
  status: string;
  license_key?: string;
  user_id: string;
  user_name?: string;
  user_email?: string;
  model_id: string;
  model_name?: string;
  created_at: string;
}

// ─── Upload History ──────────────────────────────────────────
export type UploadStatus = "testing" | "test_passed" | "test_failed" | "approved" | "rejected";

export interface UploadHistoryRecord {
  id: string;
  model_name: string;
  model_id?: string | null;
  status: UploadStatus;
  error_list: string[];
  error_summary?: string | null;
  build_log?: string | null;
  run_log?: string | null;
  created_at: string;
  resolved_at?: string | null;
}

// ─── Notifications ───────────────────────────────────────────
export type NotificationType =
  | "upload_testing"
  | "upload_passed"
  | "upload_failed"
  | "model_approved"
  | "model_rejected"
  | "info";

export interface Notification {
  id: string;
  title: string;
  message: string;
  type: NotificationType;
  is_read: boolean;
  link?: string | null;
  reference_id?: string | null;
  created_at: string;
}
