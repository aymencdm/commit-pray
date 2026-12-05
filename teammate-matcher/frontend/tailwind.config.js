/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Pine green: the brand colour (buttons, links, focus).
        brand: {
          50: "#ecf7f2",
          100: "#d4eee3",
          200: "#a9ddc8",
          400: "#3fae88",
          500: "#1b8f6b",
          600: "#0f7658",
          700: "#0c5f48",
          800: "#0a4a3a",
          900: "#07372b",
        },
        // Warm amber: reserved for match scores and highlights.
        spark: {
          100: "#fdf0c9",
          400: "#f6b932",
          500: "#e9a216",
          600: "#c47f0a",
        },
        // Ink-navy tinted neutrals replace the default cool grey.
        slate: {
          50: "#f5f8f7",
          100: "#eaf0ee",
          200: "#d9e2df",
          300: "#bccac5",
          400: "#8fa29c",
          500: "#66797a",
          600: "#4b5e62",
          700: "#35464d",
          800: "#1f2e38",
          900: "#0f1c28",
        },
      },
      fontFamily: {
        sans: ['"Figtree Variable"', "ui-sans-serif", "system-ui", "Segoe UI", "sans-serif"],
        display: ['"Bricolage Grotesque Variable"', '"Figtree Variable"', "ui-sans-serif", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15,28,40,0.05), 0 8px 24px -12px rgba(15,28,40,0.14)",
        lift: "0 2px 4px rgba(15,28,40,0.06), 0 16px 32px -14px rgba(15,28,40,0.22)",
      },
    },
  },
  plugins: [],
};
