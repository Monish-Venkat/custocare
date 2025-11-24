/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: "#0B6E4F",
          dark: "#084C3A",
          light: "#3FB98C"
        }
      }
    }
  },
  plugins: []
};

