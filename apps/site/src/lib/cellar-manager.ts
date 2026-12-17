/**
 * Enhanced Cellar Manager (V2) with Purchase Info, Storage Conditions, Tags
 * 
 * Extends the basic cellar from v1 to support:
 * - Purchase information (date, price, merchant)
 * - Storage conditions (location, condition rating, quantity)
 * - Drinking window estimation
 * - Custom tags for organization
 * - Linking to tasting notes
 */

// ============================================================================
// Type Definitions
// ============================================================================

export interface PurchaseInfo {
  date?: string;                 // ISO date string
  price?: number;                // User-entered, not validated
  currency?: 'CNY' | 'USD' | 'EUR';
  merchant?: string;             // Where purchased
}

export interface StorageInfo {
  location?: string;             // e.g., "酒窖", "客厅酒柜"
  condition?: 'ideal' | 'good' | 'risky';
  quantity: number;              // Default 1
}

export interface DrinkingWindow {
  startYear?: number;
  endYear?: number;
  basis?: string;                // Explanation (e.g., "Based on Cabernet Sauvignon aging potential")
}

export type CellarStatus = '收藏' | '待开' | '已喝' | '已送礼';

export interface CellarEntryV2 {
  id: string;
  
  // Basic info
  name: string;                  // Wine name / bottling
  vintage?: string;              // Year or "NV"
  
  // Enhanced fields
  producer?: string;             // Winery / producer
  region?: string;               // Appellation / region
  grapes?: string[];             // Grape varieties (multi-select)
  
  purchaseInfo?: PurchaseInfo;
  storageInfo?: StorageInfo;
  drinkingWindow?: DrinkingWindow;
  
  status: CellarStatus;
  
  notes?: string;                // Free-form notes
  
  linkedTastingNotes?: string[]; // Array of tasting note IDs
  
  tags?: string[];               // Custom tags like "待宴客", "日常口粮"
  
  addedAt: string;               // ISO timestamp
  updatedAt?: string;
}

export interface TastingNoteV2 {
  id: string;
  
  wineName: string;
  wineMeta?: string;             // Region/vintage/varietal补充信息
  
  cellarEntryId?: string;        // Link to cellar entry (optional)
  
  values: Record<string, string>;  // section.field → option value
  note?: string;                 // Comprehensive description
  
  rating?: number;               // Optional: 1-5 stars (personal, not objective quality)
  wouldBuyAgain?: boolean;       // Would you buy this again?
  
  createdAt: string;
}

export interface Collection {
  id: string;
  name: string;
  description?: string;
  
  items: CollectionItem[];
  
  isPublic?: boolean;            // Reserved for future social features
  createdAt: string;
  updatedAt: string;
}

export type CollectionItem = 
  | { type: 'grape'; grapeId: string }
  | { type: 'appellation'; appellationId: string }
  | { type: 'cellar-entry'; cellarEntryId: string }
  | { type: 'tasting-note'; tastingNoteId: string };

// ============================================================================
// Constants
// ============================================================================

const CELLAR_KEY_V2 = 'uwine:cellar:v2';
const TASTING_NOTES_KEY_V2 = 'uwine:tasting-notes:v2';
const TAGS_KEY = 'uwine:tags:v1';
const COLLECTIONS_KEY = 'uwine:collections:v1';

// Migrate from v1 if exists
const CELLAR_KEY_V1 = 'uwine:sommelier:cellar:v1';
const TASTING_KEY_V1 = 'uwine:sommelier:tasting:v1';

// ============================================================================
// Storage Helpers
// ============================================================================

function generateId(): string {
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 11)}`;
}

function loadCellarV2(): CellarEntryV2[] {
  try {
    const raw = localStorage.getItem(CELLAR_KEY_V2);
    if (!raw) {
      // Try migrating from v1
      return migrateFromV1();
    }
    
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    
    return parsed.filter((item: any) => 
      item && typeof item === 'object' && item.id && item.name
    );
  } catch (err) {
    console.error('Failed to load cellar:', err);
    return [];
  }
}

function saveCellarV2(entries: CellarEntryV2[]): void {
  try {
    localStorage.setItem(CELLAR_KEY_V2, JSON.stringify(entries));
  } catch (err) {
    console.error('Failed to save cellar:', err);
    throw new Error('Storage quota exceeded. Please export and clear old data.');
  }
}

function loadTastingNotesV2(): TastingNoteV2[] {
  try {
    const raw = localStorage.getItem(TASTING_NOTES_KEY_V2);
    if (!raw) {
      // Try migrating from v1
      return migrateTastingFromV1();
    }
    
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    
    return parsed.filter((item: any) => 
      item && typeof item === 'object' && item.id
    );
  } catch (err) {
    console.error('Failed to load tasting notes:', err);
    return [];
  }
}

function saveTastingNotesV2(notes: TastingNoteV2[]): void {
  try {
    localStorage.setItem(TASTING_NOTES_KEY_V2, JSON.stringify(notes));
  } catch (err) {
    console.error('Failed to save tasting notes:', err);
    throw new Error('Storage quota exceeded.');
  }
}

// ============================================================================
// Migration from V1
// ============================================================================

function migrateFromV1(): CellarEntryV2[] {
  try {
    const raw = localStorage.getItem(CELLAR_KEY_V1);
    if (!raw) return [];
    
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    
    // Convert v1 format to v2
    const migrated: CellarEntryV2[] = parsed.map((item: any) => ({
      id: item.id || generateId(),
      name: item.name || '',
      vintage: item.vintage || '',
      region: item.detail || undefined,  // v1 had 'detail' field
      status: (item.status as CellarStatus) || '收藏',
      notes: item.note || undefined,
      addedAt: item.addedAt || new Date().toISOString(),
      
      // Initialize v2 fields with defaults
      storageInfo: { quantity: 1 },
      tags: [],
    }));
    
    // Save migrated data
    saveCellarV2(migrated);
    console.log(`Migrated ${migrated.length} cellar entries from v1 to v2`);
    
    return migrated;
  } catch (err) {
    console.error('Failed to migrate cellar from v1:', err);
    return [];
  }
}

function migrateTastingFromV1(): TastingNoteV2[] {
  try {
    const raw = localStorage.getItem(TASTING_KEY_V1);
    if (!raw) return [];
    
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    
    // Convert v1 format to v2
    const migrated: TastingNoteV2[] = parsed.map((item: any) => ({
      id: item.id || generateId(),
      wineName: item.wineName || '',
      wineMeta: item.wineMeta || undefined,
      values: item.values || {},
      note: item.note || undefined,
      createdAt: item.createdAt || new Date().toISOString(),
    }));
    
    // Save migrated data
    saveTastingNotesV2(migrated);
    console.log(`Migrated ${migrated.length} tasting notes from v1 to v2`);
    
    return migrated;
  } catch (err) {
    console.error('Failed to migrate tasting notes from v1:', err);
    return [];
  }
}

// ============================================================================
// Public API — Cellar
// ============================================================================

/**
 * Get all cellar entries.
 */
export function getCellar(): CellarEntryV2[] {
  return loadCellarV2();
}

/**
 * Add a new cellar entry.
 */
export function addCellarEntry(
  data: Omit<CellarEntryV2, 'id' | 'addedAt'>,
): CellarEntryV2 {
  const entries = loadCellarV2();
  
  const entry: CellarEntryV2 = {
    ...data,
    id: generateId(),
    addedAt: new Date().toISOString(),
    storageInfo: data.storageInfo || { quantity: 1 },
    tags: data.tags || [],
  };
  
  entries.unshift(entry); // Add to beginning
  saveCellarV2(entries);
  
  return entry;
}

/**
 * Update an existing cellar entry.
 */
export function updateCellarEntry(
  id: string,
  updates: Partial<CellarEntryV2>,
): CellarEntryV2 | null {
  const entries = loadCellarV2();
  const index = entries.findIndex(e => e.id === id);
  
  if (index === -1) return null;
  
  entries[index] = {
    ...entries[index],
    ...updates,
    updatedAt: new Date().toISOString(),
  };
  
  saveCellarV2(entries);
  return entries[index];
}

/**
 * Delete a cellar entry.
 */
export function deleteCellarEntry(id: string): boolean {
  const entries = loadCellarV2();
  const filtered = entries.filter(e => e.id !== id);
  
  if (filtered.length === entries.length) return false;
  
  saveCellarV2(filtered);
  return true;
}

/**
 * Get cellar entry by ID.
 */
export function getCellarEntry(id: string): CellarEntryV2 | null {
  const entries = loadCellarV2();
  return entries.find(e => e.id === id) || null;
}

/**
 * Search cellar entries by name, region, or tags.
 */
export function searchCellar(query: string): CellarEntryV2[] {
  const entries = loadCellarV2();
  const q = query.toLowerCase().trim();
  
  if (!q) return entries;
  
  return entries.filter(e => 
    e.name.toLowerCase().includes(q) ||
    e.region?.toLowerCase().includes(q) ||
    e.producer?.toLowerCase().includes(q) ||
    e.tags?.some(tag => tag.toLowerCase().includes(q))
  );
}

/**
 * Filter cellar by status.
 */
export function filterCellarByStatus(status: CellarStatus): CellarEntryV2[] {
  const entries = loadCellarV2();
  return entries.filter(e => e.status === status);
}

/**
 * Get all unique tags across cellar entries.
 */
export function getAllTags(): string[] {
  const entries = loadCellarV2();
  const tagSet = new Set<string>();
  
  entries.forEach(e => {
    e.tags?.forEach(tag => tagSet.add(tag));
  });
  
  return Array.from(tagSet).sort();
}

// ============================================================================
// Public API — Tasting Notes
// ============================================================================

/**
 * Get all tasting notes.
 */
export function getTastingNotes(): TastingNoteV2[] {
  return loadTastingNotesV2();
}

/**
 * Add a new tasting note.
 */
export function addTastingNote(
  data: Omit<TastingNoteV2, 'id' | 'createdAt'>,
): TastingNoteV2 {
  const notes = loadTastingNotesV2();
  
  const note: TastingNoteV2 = {
    ...data,
    id: generateId(),
    createdAt: new Date().toISOString(),
  };
  
  notes.unshift(note); // Add to beginning
  saveTastingNotesV2(notes);
  
  // If linked to cellar entry, update the link
  if (note.cellarEntryId) {
    const entry = getCellarEntry(note.cellarEntryId);
    if (entry) {
      entry.linkedTastingNotes = entry.linkedTastingNotes || [];
      if (!entry.linkedTastingNotes.includes(note.id)) {
        entry.linkedTastingNotes.push(note.id);
        updateCellarEntry(note.cellarEntryId, entry);
      }
    }
  }
  
  return note;
}

/**
 * Update a tasting note.
 */
export function updateTastingNote(
  id: string,
  updates: Partial<TastingNoteV2>,
): TastingNoteV2 | null {
  const notes = loadTastingNotesV2();
  const index = notes.findIndex(n => n.id === id);
  
  if (index === -1) return null;
  
  notes[index] = { ...notes[index], ...updates };
  saveTastingNotesV2(notes);
  
  return notes[index];
}

/**
 * Delete a tasting note.
 */
export function deleteTastingNote(id: string): boolean {
  const notes = loadTastingNotesV2();
  const filtered = notes.filter(n => n.id !== id);
  
  if (filtered.length === notes.length) return false;
  
  saveTastingNotesV2(filtered);
  
  // Remove link from any cellar entries
  const entries = loadCellarV2();
  entries.forEach(entry => {
    if (entry.linkedTastingNotes?.includes(id)) {
      entry.linkedTastingNotes = entry.linkedTastingNotes.filter(tid => tid !== id);
      updateCellarEntry(entry.id, entry);
    }
  });
  
  return true;
}

/**
 * Get tasting notes linked to a specific cellar entry.
 */
export function getTastingNotesForCellar(cellarEntryId: string): TastingNoteV2[] {
  const notes = loadTastingNotesV2();
  return notes.filter(n => n.cellarEntryId === cellarEntryId);
}

// ============================================================================
// Public API — Collections
// ============================================================================

/**
 * Get all collections.
 */
export function getCollections(): Collection[] {
  try {
    const raw = localStorage.getItem(COLLECTIONS_KEY);
    if (!raw) return [];
    
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch (err) {
    console.error('Failed to load collections:', err);
    return [];
  }
}

/**
 * Create a new collection.
 */
export function createCollection(
  name: string,
  description?: string,
): Collection {
  const collections = getCollections();
  
  const collection: Collection = {
    id: generateId(),
    name: name.trim(),
    description: description?.trim(),
    items: [],
    isPublic: false,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };
  
  collections.push(collection);
  saveCollections(collections);
  
  return collection;
}

/**
 * Update a collection.
 */
export function updateCollection(
  id: string,
  updates: Partial<Collection>,
): Collection | null {
  const collections = getCollections();
  const index = collections.findIndex(c => c.id === id);
  
  if (index === -1) return null;
  
  collections[index] = {
    ...collections[index],
    ...updates,
    updatedAt: new Date().toISOString(),
  };
  
  saveCollections(collections);
  return collections[index];
}

/**
 * Delete a collection.
 */
export function deleteCollection(id: string): boolean {
  const collections = getCollections();
  const filtered = collections.filter(c => c.id !== id);
  
  if (filtered.length === collections.length) return false;
  
  saveCollections(filtered);
  return true;
}

/**
 * Add item to collection.
 */
export function addToCollection(
  collectionId: string,
  item: CollectionItem,
): boolean {
  const collections = getCollections();
  const collection = collections.find(c => c.id === collectionId);
  
  if (!collection) return false;
  
  // Check for duplicates
  const isDuplicate = collection.items.some(existing => {
    if (existing.type !== item.type) return false;
    
    switch (item.type) {
      case 'grape':
        return existing.type === 'grape' && existing.grapeId === item.grapeId;
      case 'appellation':
        return existing.type === 'appellation' && existing.appellationId === item.appellationId;
      case 'cellar-entry':
        return existing.type === 'cellar-entry' && existing.cellarEntryId === item.cellarEntryId;
      case 'tasting-note':
        return existing.type === 'tasting-note' && existing.tastingNoteId === item.tastingNoteId;
    }
  });
  
  if (isDuplicate) return false;
  
  collection.items.push(item);
  collection.updatedAt = new Date().toISOString();
  
  saveCollections(collections);
  return true;
}

/**
 * Remove item from collection.
 */
export function removeFromCollection(
  collectionId: string,
  itemType: CollectionItem['type'],
  itemId: string,
): boolean {
  const collections = getCollections();
  const collection = collections.find(c => c.id === collectionId);
  
  if (!collection) return false;
  
  const initialLength = collection.items.length;
  
  collection.items = collection.items.filter(item => {
    if (item.type !== itemType) return true;
    
    switch (itemType) {
      case 'grape':
        return item.type !== 'grape' || item.grapeId !== itemId;
      case 'appellation':
        return item.type !== 'appellation' || item.appellationId !== itemId;
      case 'cellar-entry':
        return item.type !== 'cellar-entry' || item.cellarEntryId !== itemId;
      case 'tasting-note':
        return item.type !== 'tasting-note' || item.tastingNoteId !== itemId;
    }
  });
  
  if (collection.items.length === initialLength) return false;
  
  collection.updatedAt = new Date().toISOString();
  saveCollections(collections);
  return true;
}

function saveCollections(collections: Collection[]): void {
  try {
    localStorage.setItem(COLLECTIONS_KEY, JSON.stringify(collections));
  } catch (err) {
    console.error('Failed to save collections:', err);
    throw new Error('Storage quota exceeded.');
  }
}

// ============================================================================
// Export/Import
// ============================================================================

/**
 * Export all data as JSON.
 */
export function exportAllData(): string {
  const data = {
    version: '2.0',
    exportedAt: new Date().toISOString(),
    cellar: getCellar(),
    tastingNotes: getTastingNotes(),
    collections: getCollections(),
    tags: getAllTags(),
  };
  
  return JSON.stringify(data, null, 2);
}

/**
 * Import data from JSON string.
 * WARNING: This will overwrite existing data!
 */
export function importAllData(jsonString: string): void {
  try {
    const imported = JSON.parse(jsonString);
    
    if (imported.version !== '2.0') {
      throw new Error(`Unsupported version: ${imported.version}. Expected 2.0`);
    }
    
    // Validate structure
    if (!Array.isArray(imported.cellar) || !Array.isArray(imported.tastingNotes)) {
      throw new Error('Invalid data structure');
    }
    
    // Save imported data
    saveCellarV2(imported.cellar);
    saveTastingNotesV2(imported.tastingNotes);
    saveCollections(imported.collections || []);
    
    console.log(`Imported ${imported.cellar.length} cellar entries, ${imported.tastingNotes.length} tasting notes`);
  } catch (err) {
    console.error('Failed to import data:', err);
    throw new Error('Invalid JSON or incompatible version');
  }
}

/**
 * Clear all cellar and tasting data.
 * Keeps profile and collections intact.
 */
export function clearCellarAndTastingData(): void {
  localStorage.removeItem(CELLAR_KEY_V2);
  localStorage.removeItem(TASTING_NOTES_KEY_V2);
  localStorage.removeItem(TAGS_KEY);
  
  console.log('Cleared cellar and tasting data');
}
