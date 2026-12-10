# Stack variations

All variations share the core: Vite + React 19 + TS, TanStack Router/Query,
Tailwind v4, shadcn/ui, react-hook-form + Zod. Only the adds differ.

## default-webapp

Most apps, general-purpose tools. Adds nothing. Design: clean, modern, functional.

## content-showcase

Landing page / portfolio / docs. Adds `marked`. Design: typography scale,
reading experience, whitespace over density.

## data-dashboard

Analytics / admin / data-viz. Adds Recharts, date-fns. Design: data density,
scanning patterns, tables that stay sortable and filterable.

## complex-application

CRM / multi-view SaaS. Adds Zustand, date-fns. Design: navigation patterns,
state architecture (server state in TanStack Query, client state in Zustand —
never duplicate), performance under many views.
