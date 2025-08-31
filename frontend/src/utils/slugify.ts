export function slugify(input: string): string {
  return input
    .toLowerCase()
    .normalize("NFD")               // accents
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)+/g, "")
    .slice(0, 255);                 // le swagger maxLength = 255
}
