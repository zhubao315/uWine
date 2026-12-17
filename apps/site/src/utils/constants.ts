// Site-wide constants for pages that build absolute-ish hrefs from the base path.
export const SITE_BASE: string = import.meta.env.BASE_URL?.endsWith('/')
  ? (import.meta.env.BASE_URL as string).replace(/\/$/, '')
  : (import.meta.env.BASE_URL as string) || '';
