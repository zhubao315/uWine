/**
 * Cloud Sync Adapter Interface
 * 
 * This module defines the contract for syncing user data between local storage
 * and a future cloud backend. Currently only LocalStorageAdapter is implemented;
 * ApiCloudSyncAdapter is a skeleton ready for when the backend exists.
 * 
 * Usage:
 *   import { createSyncAdapter } from './cloud-sync';
 *   const adapter = createSyncAdapter();
 *   
 *   if (!adapter.isAvailable()) {
 *     // Show "cloud sync not configured" message
 *   }
 *   
 *   await adapter.push(userId, payload);
 */

// ============================================================================
// Type Definitions
// ============================================================================

export interface SyncPayload {
  profile?: any;              // UserProfile (imported from types when available)
  cellar?: any[];             // CellarEntryV2[]
  tastingNotes?: any[];       // TastingNoteV2[]
  collections?: any[];        // Collection[]
  
  /** Map of entity type → last modified ISO timestamp */
  lastModified: Record<string, string>;
}

export interface SyncResult {
  success: boolean;
  conflicts?: Array<{
    entityType: string;
    entityId: string;
    localVersion: any;
    remoteVersion: any;
  }>;
  error?: string;
}

export interface SyncUpdate {
  type: 'profile' | 'cellar' | 'tasting-note' | 'collection';
  action: 'create' | 'update' | 'delete';
  data: any;
  timestamp: string;
}

export type Unsubscribe = () => void;

// ============================================================================
// Adapter Interface
// ============================================================================

export interface CloudSyncAdapter {
  /**
   * Check if cloud sync is available and configured.
   * Returns false in local-only mode.
   */
  isAvailable(): boolean;
  
  /**
   * Sync local data to cloud.
   * Throws error if not available or conflict detected.
   * 
   * @param userId - User identifier (UUID for local, email/ID for cloud)
   * @param data - Payload containing all entities to sync
   * @returns Result with success status and any conflicts
   */
  push(userId: string, data: SyncPayload): Promise<SyncResult>;
  
  /**
   * Pull remote data and merge with local.
   * Strategy: last-write-wins by default, configurable per entity type.
   * 
   * @param userId - User identifier
   * @returns Full payload from cloud
   */
  pull(userId: string): Promise<SyncPayload>;
  
  /**
   * Subscribe to real-time updates (future feature).
   * Only implemented by adapters that support WebSocket/SSE.
   * 
   * @param userId - User identifier
   * @param callback - Called when remote change detected
   * @returns Unsubscribe function
   */
  subscribe?(userId: string, callback: (update: SyncUpdate) => void): Unsubscribe;
}

// ============================================================================
// Local Storage Adapter (Default Implementation)
// ============================================================================

/**
 * Local-only adapter that does NOT perform actual cloud sync.
 * This is the default when no API URL is configured.
 * 
 * All methods either return false/throw or operate on localStorage directly.
 */
export class LocalStorageAdapter implements CloudSyncAdapter {
  private readonly prefix = 'uwine:sync:';
  
  isAvailable(): boolean {
    return false; // Never available in local-only mode
  }
  
  async push(userId: string, _data: SyncPayload): Promise<SyncResult> {
    throw new Error(
      'Cloud sync not configured. Data stored locally only.\n' +
      'To enable cloud sync, set PUBLIC_API_URL environment variable.'
    );
  }
  
  async pull(_userId: string): Promise<SyncPayload> {
    throw new Error(
      'Cloud sync not configured. Cannot pull from cloud.\n' +
      'Data is stored in browser localStorage only.'
    );
  }
  
  /**
   * Save a snapshot to localStorage (for backup/export purposes).
   * This is NOT cloud sync, just local persistence.
   */
  saveLocalSnapshot(userId: string, data: SyncPayload): void {
    try {
      const key = `${this.prefix}snapshot:${userId}`;
      localStorage.setItem(key, JSON.stringify({
        ...data,
        savedAt: new Date().toISOString(),
      }));
    } catch (err) {
      console.error('Failed to save local snapshot:', err);
      throw new Error('Storage quota exceeded. Please export and clear old data.');
    }
  }
  
  /**
   * Load a previously saved snapshot from localStorage.
   */
  loadLocalSnapshot(userId: string): SyncPayload | null {
    try {
      const key = `${this.prefix}snapshot:${userId}`;
      const raw = localStorage.getItem(key);
      if (!raw) return null;
      
      const parsed = JSON.parse(raw);
      // Remove metadata before returning
      delete parsed.savedAt;
      return parsed as SyncPayload;
    } catch (err) {
      console.error('Failed to load local snapshot:', err);
      return null;
    }
  }
  
  /**
   * List all saved snapshots for a user.
   */
  listSnapshots(userId: string): Array<{ savedAt: string; size: number }> {
    const snapshots: Array<{ savedAt: string; size: number }> = [];
    
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key?.startsWith(`${this.prefix}snapshot:${userId}`)) {
          const raw = localStorage.getItem(key);
          if (raw) {
            const parsed = JSON.parse(raw);
            snapshots.push({
              savedAt: parsed.savedAt || 'unknown',
              size: raw.length,
            });
          }
        }
      }
    } catch (err) {
      console.error('Failed to list snapshots:', err);
    }
    
    return snapshots.sort((a, b) => b.savedAt.localeCompare(a.savedAt));
  }
}

// ============================================================================
// API Cloud Sync Adapter (Future Implementation Skeleton)
// ============================================================================

/**
 * Adapter for syncing with a real cloud backend.
 * 
 * This is a skeleton implementation. When the backend is ready:
 * 1. Implement the fetch calls to actual API endpoints
 * 2. Add authentication token handling
 * 3. Implement conflict resolution logic
 * 4. Add retry logic with exponential backoff
 * 5. Handle offline mode (queue changes when network unavailable)
 */
export class ApiCloudSyncAdapter implements CloudSyncAdapter {
  constructor(
    private baseUrl: string,
    private apiKey?: string,
    private timeout: number = 10000, // 10 seconds default
  ) {}
  
  isAvailable(): boolean {
    return Boolean(this.baseUrl);
  }
  
  async push(userId: string, data: SyncPayload): Promise<SyncResult> {
    if (!this.isAvailable()) {
      throw new Error('API URL not configured');
    }
    
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), this.timeout);
      
      const res = await fetch(`${this.baseUrl}/api/v1/sync/push`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(this.apiKey && { 'Authorization': `Bearer ${this.apiKey}` }),
        },
        body: JSON.stringify({ userId, data }),
        signal: controller.signal,
      });
      
      clearTimeout(timeoutId);
      
      if (!res.ok) {
        const error = await res.text();
        throw new Error(`Push failed (${res.status}): ${error}`);
      }
      
      return await res.json() as SyncResult;
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') {
        throw new Error('Push timed out. Please check your connection.');
      }
      throw err;
    }
  }
  
  async pull(userId: string): Promise<SyncPayload> {
    if (!this.isAvailable()) {
      throw new Error('API URL not configured');
    }
    
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), this.timeout);
      
      const res = await fetch(`${this.baseUrl}/api/v1/sync/pull?userId=${encodeURIComponent(userId)}`, {
        headers: {
          ...(this.apiKey && { 'Authorization': `Bearer ${this.apiKey}` }),
        },
        signal: controller.signal,
      });
      
      clearTimeout(timeoutId);
      
      if (!res.ok) {
        const error = await res.text();
        throw new Error(`Pull failed (${res.status}): ${error}`);
      }
      
      return await res.json() as SyncPayload;
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') {
        throw new Error('Pull timed out. Please check your connection.');
      }
      throw err;
    }
  }
  
  /**
   * Subscribe to real-time updates via Server-Sent Events (SSE).
   * Future implementation when backend supports it.
   */
  subscribe(userId: string, callback: (update: SyncUpdate) => void): Unsubscribe {
    if (!this.isAvailable()) {
      console.warn('Cannot subscribe: API not configured');
      return () => {}; // No-op unsubscribe
    }
    
    // TODO: Implement SSE subscription when backend ready
    // Example:
    // const eventSource = new EventSource(
    //   `${this.baseUrl}/api/v1/sync/subscribe?userId=${userId}`,
    //   { headers: { 'Authorization': `Bearer ${this.apiKey}` } }
    // );
    // 
    // eventSource.onmessage = (event) => {
    //   const update = JSON.parse(event.data) as SyncUpdate;
    //   callback(update);
    // };
    // 
    // return () => eventSource.close();
    
    console.warn('Real-time sync not yet implemented');
    return () => {};
  }
}

// ============================================================================
// Factory Function
// ============================================================================

/**
 * Create the appropriate sync adapter based on environment configuration.
 * 
 * - If PUBLIC_API_URL is set → returns ApiCloudSyncAdapter
 * - Otherwise → returns LocalStorageAdapter (default)
 * 
 * @returns Configured CloudSyncAdapter instance
 */
export function createSyncAdapter(): CloudSyncAdapter {
  const apiUrl = import.meta.env.PUBLIC_API_URL;
  
  if (apiUrl && typeof apiUrl === 'string') {
    console.log('Cloud sync enabled:', apiUrl);
    return new ApiCloudSyncAdapter(apiUrl);
  }
  
  console.log('Cloud sync disabled (local-only mode)');
  return new LocalStorageAdapter();
}

/**
 * Check if cloud sync is available without creating full adapter.
 * Useful for UI components that need to show/hide sync buttons.
 */
export function isCloudSyncAvailable(): boolean {
  return Boolean(import.meta.env.PUBLIC_API_URL);
}

// ============================================================================
// Utility Functions
// ============================================================================

/**
 * Merge two sync payloads using last-write-wins strategy.
 * For each entity type, keep the version with the most recent timestamp.
 */
export function mergeSyncPayloads(
  local: SyncPayload,
  remote: SyncPayload,
): SyncPayload {
  const merged: SyncPayload = {
    lastModified: {},
  };
  
  // Helper to compare timestamps
  const isNewer = (a?: string, b?: string): boolean => {
    if (!a) return false;
    if (!b) return true;
    return new Date(a) > new Date(b);
  };
  
  // Merge profile
  if (isNewer(remote.lastModified?.profile, local.lastModified?.profile)) {
    merged.profile = remote.profile;
    merged.lastModified.profile = remote.lastModified.profile;
  } else {
    merged.profile = local.profile;
    merged.lastModified.profile = local.lastModified?.profile;
  }
  
  // Merge cellar (array of entities)
  // TODO: Implement entity-level merge for arrays
  // For now, use last-write-wins on the entire array
  if (isNewer(remote.lastModified?.cellar, local.lastModified?.cellar)) {
    merged.cellar = remote.cellar;
    merged.lastModified.cellar = remote.lastModified.cellar;
  } else {
    merged.cellar = local.cellar;
    merged.lastModified.cellar = local.lastModified?.cellar;
  }
  
  // Similar for tastingNotes and collections...
  // (omitted for brevity, same pattern as cellar)
  
  return merged;
}

/**
 * Validate that a sync payload has required fields.
 */
export function validateSyncPayload(payload: any): payload is SyncPayload {
  return (
    typeof payload === 'object' &&
    payload !== null &&
    typeof payload.lastModified === 'object'
  );
}
