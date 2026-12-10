# Performance checklist

Targets: INP < 200ms · LCP < 2.5s · CLS < 0.1. Measure on the device preview
(`kp-build --serve`), not by assertion.

- [ ] Route-level lazy loading / code-splitting (TanStack Router code splitting)
- [ ] React Compiler where the template enables it; otherwise memoize hot paths
- [ ] Images: WebP/AVIF, explicit width/height (CLS), lazy below the fold
- [ ] Fonts: single variable font file, `font-display: swap`, preloaded
- [ ] No layout shift from late-loaded UI: reserve space for async panels
- [ ] Bundle check after build: quote dist size + the largest chunks
- [ ] Known iSH limit: `vite-plugin-pwa` workbox generation fails under iSH —
      build without `--pwa` and state that in the report (BUILD_ON_DEVICE.md)
