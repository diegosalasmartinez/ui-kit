// Theme template for Tailwind CSS 3 (tailwind.config.mjs). Merge into the
// project's config and replace every TODO with the brand values.
import defaultTheme from "tailwindcss/defaultTheme";
import plugin from "tailwindcss/plugin";

// Type scale: 8 roles, one style each (text-display … text-caption). Never
// text-sm/text-2xl/text-[15px] or leading-* for text. Headings grow from
// phone (~390 px) to desktop (~1050 px) with clamp(); reading text is fixed.
const TYPE = {
    display: ["clamp(2rem, 1.4rem + 2.4vw, 3rem)", { lineHeight: "1.05", letterSpacing: "-0.02em", fontWeight: "800" }],
    h1: ["clamp(1.75rem, 1.45rem + 1.2vw, 2.25rem)", { lineHeight: "1.15", letterSpacing: "-0.01em", fontWeight: "800" }],
    h2: ["clamp(1.5rem, 1.25rem + 1vw, 1.875rem)", { lineHeight: "1.2", fontWeight: "700" }],
    h3: ["clamp(1.125rem, 1.03rem + 0.4vw, 1.25rem)", { lineHeight: "1.3", fontWeight: "700" }],
    lead: ["clamp(1rem, 0.93rem + 0.3vw, 1.125rem)", { lineHeight: "1.6" }],
    body: ["1rem", { lineHeight: "1.6" }],
    small: ["0.875rem", { lineHeight: "1.5" }],
    caption: ["0.75rem", { lineHeight: "1.4" }],
};

const typeStyle = ([fontSize, rest]) => ({ fontSize, ...rest });

/** @type {import('tailwindcss').Config} */
export default {
    content: ["./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}"],
    theme: {
        extend: {
            fontFamily: { sans: ["TODO Family", ...defaultTheme.fontFamily.sans] },
            fontSize: TYPE,
            // Brand colors with their contrast noted (scripts/contrast.py).
            colors: {
                primary: { DEFAULT: "#TODO", dark: "#TODO", light: "#TODO" },
                accent: { DEFAULT: "#TODO", light: "#TODO", ink: "#TODO" },
                ink: "#TODO",
                muted: "#TODO",
                surface: "#TODO",
                line: "#TODO",
            },
            borderRadius: { control: "0.5rem", card: "0.75rem", pill: "9999px" },
        },
    },
    plugins: [
        plugin(({ addBase }) => {
            addBase({
                body: typeStyle(TYPE.body),
                h1: typeStyle(TYPE.h1),
                h2: typeStyle(TYPE.h2),
                h3: typeStyle(TYPE.h3),
                "button, [role=button], a, label, summary": { touchAction: "manipulation" },
                "@media (prefers-reduced-motion: reduce)": {
                    "*, *::before, *::after": {
                        animationDuration: "0.01ms !important",
                        animationIterationCount: "1 !important",
                        transitionDuration: "0.01ms !important",
                        scrollBehavior: "auto !important",
                    },
                },
            });
        }),
    ],
};
