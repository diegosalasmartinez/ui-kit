// Brand tones that take turns across repeated parts (rows, cards, shortcuts)
// so a page is never monochrome. Class strings must be complete and literal:
// Tailwind only generates classes it finds written out in the source.
// Replace the token names with the project's (see theme.tw4.css / tw3.mjs).

export interface Tone {
    /** Soft panel background. */
    panel: string;
    /** Solid fill (badge, solid card). */
    solid: string;
    /** Text on the solid fill (checked with contrast.py --ink). */
    onSolid: string;
    /** Chip or link on the soft panel: border and text share one hue. */
    chip: string;
    /** Outlined shortcut or button. */
    outline: string;
}

export const TONES: Tone[] = [
    {
        panel: "bg-primary-light",
        solid: "bg-primary",
        onSolid: "text-white",
        chip: "bg-white text-primary hover:bg-primary hover:text-white",
        outline: "border-primary text-primary hover:bg-primary-light",
    },
    {
        // A light accent (yellow) does not read on white: text and border use its ink.
        panel: "bg-accent-light",
        solid: "bg-accent",
        onSolid: "text-on-accent",
        chip: "bg-white text-accent-ink hover:bg-accent hover:text-on-accent",
        outline: "border-accent-ink text-accent-ink hover:bg-accent-light",
    },
    // Add one entry per brand accent.
];

export const tone = (i: number): Tone => TONES[i % TONES.length];
