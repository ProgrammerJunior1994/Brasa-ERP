import js from "@eslint/js";
import eslintPluginPrettier from "eslint-plugin-prettier/recommended";
import globals from "globals";
import reactHooks from "eslint-plugin-react-hooks";
import reactRefresh from "eslint-plugin-react-refresh";

export default [
  {
    ignores: [
      "dist",
      ".output",
      ".vinxi",
      ".oj-cache",
      "tools/oxlint",
      "expo",
      "mobile",
      "desktop",
      ".lovable",
      ".agent",
      ".agents",
      ".claude",
      ".claude-plugin",
      ".codex",
      ".continue",
      ".cursor",
      ".gemini",
      ".opencode",
      ".pi",
      ".roo",
      ".windsurf",
      ".workspace",
      "src/integrations/supabase",
      "src/routes/lovable/email",
      "src/routes/email/unsubscribe.ts",
      "src/lib/email-templates",
    ],
  },
  {
    ...js.configs.recommended,
    files: ["**/*.{js,jsx}"],
    languageOptions: {
      ecmaVersion: "latest",
      globals: { ...globals.browser, ...globals.node },
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
    plugins: {
      "react-hooks": reactHooks,
      "react-refresh": reactRefresh,
    },
    rules: {
      ...reactHooks.configs.recommended.rules,
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "server-only",
              message:
                "TanStack Start does not use the Next.js `server-only` package. Rename the module to `*.server.js` or mark it with `@tanstack/react-start/server-only`.",
            },
          ],
        },
      ],
      "react-refresh/only-export-components": ["warn", { allowConstantExport: true }],
    },
  },
  eslintPluginPrettier,
  { rules: { "prettier/prettier": "warn" } },
];
