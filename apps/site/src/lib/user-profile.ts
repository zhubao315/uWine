/**
 * User Profile & Preferences Management (Local-First)
 * 
 * Handles user account setup, taste preferences, and privacy settings.
 * All data stored in localStorage; cloud sync is a future enhancement.
 */

import { createSyncAdapter, type CloudSyncAdapter } from './cloud-sync';

// ============================================================================
// Type Definitions
// ============================================================================

export interface TastePreferences {
  bodyPreference: 'light' | 'medium' | 'full' | null;
  tanninPreference: 'low' | 'medium' | 'high' | null;
  acidityPreference: 'low' | 'medium' | 'high' | null;
  sweetnessPreference: 'dry' | 'off-dry' | 'sweet' | null;
  
  favoriteGrapes: string[];      // grape IDs
  favoriteRegions: string[];     // appellation IDs
  
  experienceLevel: 'beginner' | 'enthusiast' | 'advanced';
  
  dietaryNotes?: string[];       // e.g., ["vegetarian", "no-red-meat"]
}

export interface PrivacySettings {
  allowAnonymousStats: boolean;  // default true
  exportFormat: 'json' | 'csv';
  autoDeleteAfterDays?: number;  // optional TTL (not implemented yet)
}

export interface UserProfile {
  id: string;                    // Local UUID
  nickname: string;              // Required
  email?: string;                // Optional, for export identification
  
  preferences: TastePreferences;
  privacy: PrivacySettings;
  
  createdAt: string;             // ISO timestamp
  
  // Future cloud sync fields (reserved)
  syncEnabled?: boolean;         // default false
  lastSyncAt?: string;
}

// ============================================================================
// Constants
// ============================================================================

const PROFILE_KEY = 'uwine:profile:v1';
const TASTE_PROFILE_KEY = 'uwine:taste-profile-derived:v1';

const DEFAULT_PRIVACY: PrivacySettings = {
  allowAnonymousStats: true,
  exportFormat: 'json',
};

const DEFAULT_PREFERENCES: TastePreferences = {
  bodyPreference: null,
  tanninPreference: null,
  acidityPreference: null,
  sweetnessPreference: null,
  favoriteGrapes: [],
  favoriteRegions: [],
  experienceLevel: 'beginner',
  dietaryNotes: [],
};

// ============================================================================
// Storage Helpers
// ============================================================================

function generateId(): string {
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 11)}`;
}

function loadProfile(): UserProfile | null {
  try {
    const raw = localStorage.getItem(PROFILE_KEY);
    if (!raw) return null;
    
    const parsed = JSON.parse(raw);
    
    // Validate required fields
    if (!parsed.id || !parsed.nickname || !parsed.preferences) {
      console.warn('Invalid profile data, clearing');
      localStorage.removeItem(PROFILE_KEY);
      return null;
    }
    
    return parsed as UserProfile;
  } catch (err) {
    console.error('Failed to load profile:', err);
    return null;
  }
}

function saveProfile(profile: UserProfile): void {
  try {
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
  } catch (err) {
    console.error('Failed to save profile:', err);
    throw new Error('Storage quota exceeded. Please export and clear old data.');
  }
}

// ============================================================================
// Public API
// ============================================================================

/**
 * Get current user profile, or null if not set up yet.
 */
export function getUserProfile(): UserProfile | null {
  return loadProfile();
}

/**
 * Check if user has completed onboarding.
 */
export function hasCompletedOnboarding(): boolean {
  return loadProfile() !== null;
}

/**
 * Create or update user profile.
 * If no profile exists, creates new one with generated ID.
 */
export function saveUserProfile(
  data: { nickname: string } & Partial<Omit<UserProfile, 'preferences' | 'privacy'>> & {
    preferences?: Partial<TastePreferences>;
    privacy?: Partial<PrivacySettings>;
  },
): UserProfile {
  const existing = loadProfile();
  
  const profile: UserProfile = {
    id: existing?.id || generateId(),
    nickname: data.nickname.trim(),
    email: data.email?.trim() || undefined,
    
    preferences: {
      ...DEFAULT_PREFERENCES,
      ...(existing?.preferences || {}),
      ...(data.preferences || {}),
    },
    
    privacy: {
      ...DEFAULT_PRIVACY,
      ...(existing?.privacy || {}),
      ...(data.privacy || {}),
    },
    
    createdAt: existing?.createdAt || new Date().toISOString(),
    
    syncEnabled: false, // Always false in local-only mode
    lastSyncAt: undefined,
  };
  
  saveProfile(profile);
  return profile;
}

/**
 * Update taste preferences only.
 */
export function updateTastePreferences(
  updates: Partial<TastePreferences>,
): TastePreferences | null {
  const profile = loadProfile();
  if (!profile) return null;
  
  profile.preferences = {
    ...profile.preferences,
    ...updates,
  };
  
  saveProfile(profile);
  return profile.preferences;
}

/**
 * Update privacy settings only.
 */
export function updatePrivacySettings(
  updates: Partial<PrivacySettings>,
): PrivacySettings | null {
  const profile = loadProfile();
  if (!profile) return null;
  
  profile.privacy = {
    ...profile.privacy,
    ...updates,
  };
  
  saveProfile(profile);
  return profile.privacy;
}

/**
 * Delete user profile and all associated data.
 * This is irreversible!
 */
export function deleteUserProfile(): void {
  localStorage.removeItem(PROFILE_KEY);
  localStorage.removeItem(TASTE_PROFILE_KEY);
  
  // Note: We do NOT delete cellar/tasting notes here,
  // as they may be useful even without a profile.
  // User can manually clear those via settings UI.
}

/**
 * Export profile data as JSON or CSV.
 */
export function exportProfileData(format: 'json' | 'csv' = 'json'): string {
  const profile = loadProfile();
  if (!profile) {
    throw new Error('No profile to export');
  }
  
  if (format === 'json') {
    return JSON.stringify(profile, null, 2);
  }
  
  // CSV format (simplified)
  const rows = [
    ['Field', 'Value'],
    ['ID', profile.id],
    ['Nickname', profile.nickname],
    ['Email', profile.email || ''],
    ['Experience Level', profile.preferences.experienceLevel],
    ['Body Preference', profile.preferences.bodyPreference || ''],
    ['Tannin Preference', profile.preferences.tanninPreference || ''],
    ['Acidity Preference', profile.preferences.acidityPreference || ''],
    ['Sweetness Preference', profile.preferences.sweetnessPreference || ''],
    ['Favorite Grapes', profile.preferences.favoriteGrapes.join('; ')],
    ['Favorite Regions', profile.preferences.favoriteRegions.join('; ')],
    ['Created At', profile.createdAt],
  ];
  
  return rows.map(row => row.map(cell => `"${cell}"`).join(',')).join('\n');
}

/**
 * Import profile from JSON string.
 * Overwrites existing profile.
 */
export function importProfile(jsonString: string): UserProfile {
  try {
    const imported = JSON.parse(jsonString) as UserProfile;
    
    // Validate required fields
    if (!imported.nickname || !imported.preferences) {
      throw new Error('Invalid profile format');
    }
    
    // Generate new ID to avoid conflicts
    imported.id = generateId();
    imported.createdAt = new Date().toISOString();
    
    saveProfile(imported);
    return imported;
  } catch (err) {
    console.error('Failed to import profile:', err);
    throw new Error('Invalid JSON or missing required fields');
  }
}

// ============================================================================
// Onboarding Questionnaire Data
// ============================================================================

export interface OnboardingQuestion {
  id: keyof TastePreferences | 'experience' | 'confirm-age';
  question: string;
  type: 'single-choice' | 'multi-choice' | 'text';
  options?: Array<{ value: string; label: string }>;
  required: boolean;
}

export const ONBOARDING_QUESTIONS: OnboardingQuestion[] = [
  {
    id: 'confirm-age',
    question: '我确认已达到当地法定饮酒年龄',
    type: 'single-choice',
    options: [
      { value: 'yes', label: '是' },
      { value: 'no', label: '否（未成年人请勿饮酒）' },
    ],
    required: true,
  },
  {
    id: 'experienceLevel',
    question: '你的葡萄酒经验水平？',
    type: 'single-choice',
    options: [
      { value: 'beginner', label: '初学者 — 刚开始探索葡萄酒' },
      { value: 'enthusiast', label: '爱好者 — 了解基本品种与产区' },
      { value: 'advanced', label: '进阶者 — 关注风土、酿造与陈年潜力' },
    ],
    required: true,
  },
  {
    id: 'bodyPreference',
    question: '你更喜欢哪种酒体？',
    type: 'single-choice',
    options: [
      { value: 'light', label: '轻盈 — 清爽易饮，低到中等单宁' },
      { value: 'medium', label: '中等 — 平衡型，适合大多数场合' },
      { value: 'full', label: '饱满 — 浓郁厚重，高单宁或高酒精度' },
    ],
    required: false,
  },
  {
    id: 'tanninPreference',
    question: '你对单宁的偏好？',
    type: 'single-choice',
    options: [
      { value: 'low', label: '柔和 — 不喜欢涩感' },
      { value: 'medium', label: '适中 — 可以接受轻微涩感' },
      { value: 'high', label: '充沛 — 喜欢结构感与陈年潜力' },
    ],
    required: false,
  },
  {
    id: 'acidityPreference',
    question: '你更喜欢酸度高的还是低的？',
    type: 'single-choice',
    options: [
      { value: 'low', label: '圆润 — 酸度不明显，口感柔和' },
      { value: 'medium', label: '适中 — 有一定酸度但不尖锐' },
      { value: 'high', label: '清爽 — 高酸度，清新开胃' },
    ],
    required: false,
  },
  {
    id: 'sweetnessPreference',
    question: '你偏好甜度如何？',
    type: 'single-choice',
    options: [
      { value: 'dry', label: '干型 — 几乎无残糖' },
      { value: 'off-dry', label: '半干 — 微甜， balancing acidity' },
      { value: 'sweet', label: '甜型 — 明显甜味，适合甜点搭配' },
    ],
    required: false,
  },
];

/**
 * Process onboarding answers and create profile.
 */
export function processOnboardingAnswers(
  nickname: string,
  answers: Record<string, string | string[]>,
): UserProfile {
  // Check age confirmation
  if (answers['confirm-age'] !== 'yes') {
    throw new Error('Must confirm legal drinking age');
  }
  
  // Build a partial object; saveUserProfile merges with DEFAULT_PREFERENCES,
  // which supplies favoriteGrapes/favoriteRegions/experienceLevel defaults.
  const preferences = {
    ...(answers.experienceLevel ? { experienceLevel: answers.experienceLevel as TastePreferences['experienceLevel'] } : {}),
    ...(answers.bodyPreference ? { bodyPreference: answers.bodyPreference as TastePreferences['bodyPreference'] } : {}),
    ...(answers.tanninPreference ? { tanninPreference: answers.tanninPreference as TastePreferences['tanninPreference'] } : {}),
    ...(answers.acidityPreference ? { acidityPreference: answers.acidityPreference as TastePreferences['acidityPreference'] } : {}),
    ...(answers.sweetnessPreference ? { sweetnessPreference: answers.sweetnessPreference as TastePreferences['sweetnessPreference'] } : {}),
  };

  return saveUserProfile({
    nickname,
    // Cast is safe: DEFAULT_PREFERENCES fills every required field before the
    // spread in saveUserProfile resolves the final object.
    preferences: preferences as Partial<TastePreferences>,
  });
}

// ============================================================================
// Derived Taste Profile (from behavior)
// ============================================================================

export interface DerivedTasteProfile {
  topGrapes: Array<{ id: string; score: number }>;
  topRegions: Array<{ id: string; score: number }>;
  
  averageRating?: number;        // From tasting notes (if available)
  preferredBodyDistribution: Record<string, number>;  // light/medium/full counts
  
  lastUpdated: string;
}

/**
 * Compute derived taste profile from user's behavior.
 * This is called periodically to update recommendations.
 */
export function computeDerivedTasteProfile(): DerivedTasteProfile | null {
  const profile = loadProfile();
  if (!profile) return null;
  
  // TODO: Implement actual computation from cellar/tasting history
  // For now, return placeholder based on explicit preferences
  
  const bodyDist: Record<string, number> = { light: 0, medium: 0, full: 0 };
  if (profile.preferences.bodyPreference) {
    bodyDist[profile.preferences.bodyPreference] = 1;
  }
  
  return {
    topGrapes: profile.preferences.favoriteGrapes.map(id => ({ id, score: 1.0 })),
    topRegions: profile.preferences.favoriteRegions.map(id => ({ id, score: 1.0 })),
    preferredBodyDistribution: bodyDist,
    lastUpdated: new Date().toISOString(),
  };
}

/**
 * Save derived taste profile to localStorage.
 */
export function saveDerivedTasteProfile(profile: DerivedTasteProfile): void {
  try {
    localStorage.setItem(TASTE_PROFILE_KEY, JSON.stringify(profile));
  } catch (err) {
    console.error('Failed to save derived taste profile:', err);
  }
}

/**
 * Load derived taste profile.
 */
export function loadDerivedTasteProfile(): DerivedTasteProfile | null {
  try {
    const raw = localStorage.getItem(TASTE_PROFILE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as DerivedTasteProfile;
  } catch (err) {
    console.error('Failed to load derived taste profile:', err);
    return null;
  }
}
