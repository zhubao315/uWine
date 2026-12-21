/**
 * Atlas visual archive helpers (R49).
 *
 * Pure functions over already-registered image records. A region/winery page
 * either shows a real, credited photo from the registry or an explicit
 * placeholder -- never a generated image or another region's photo.
 */

import type { RegionImage } from './data';

export interface AtlasEntityLike {
  id: string;
  entity_type: string;
}

export interface PhotoBucket {
  total: number;
  withPhoto: number;
}

export interface AtlasPhotoCoverage {
  total: number;
  withPhoto: number;
  withoutPhoto: number;
  countries: PhotoBucket;
  regions: PhotoBucket;
  wineries: PhotoBucket;
  /** All registered images are external Wikimedia URLs today. */
  externalOnly: number;
}

export function photoForEntity(
  entityId: string,
  images: Record<string, RegionImage>,
): RegionImage | null {
  return images[entityId] ?? null;
}

function bucket(ids: string[], images: Record<string, RegionImage>): PhotoBucket {
  return { total: ids.length, withPhoto: ids.filter((id) => Boolean(images[id])).length };
}

export function atlasPhotoCoverage(
  entities: AtlasEntityLike[],
  images: Record<string, RegionImage>,
): AtlasPhotoCoverage {
  const countries = entities.filter((e) => e.entity_type === 'country').map((e) => e.id);
  const wineries = entities.filter((e) => e.entity_type === 'winery').map((e) => e.id);
  const regions = entities
    .filter((e) => e.entity_type !== 'country' && e.entity_type !== 'winery')
    .map((e) => e.id);
  const withPhoto = entities.filter((e) => Boolean(images[e.id])).length;
  return {
    total: entities.length,
    withPhoto,
    withoutPhoto: entities.length - withPhoto,
    countries: bucket(countries, images),
    regions: bucket(regions, images),
    wineries: bucket(wineries, images),
    externalOnly: withPhoto,
  };
}
