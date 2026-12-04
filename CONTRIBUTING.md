# Contributing

Changes go through pull requests. State the behavior or breed you are adding, attach actual runner screenshots or GIFs for rendering changes and describe which platform you used.

1. Install Node.js 24, Rust stable and the OS toolchain noted in the [release runbook](docs/RELEASE.md).
2. Run `npm ci` and `npm run test:fast`. Use `npm run tauri:dev` to exercise the actual desktop app.
3. Test both render modes for pet changes. Use an isolated absolute `KUROPET_DATA_DIR` for local experiments. Run `npx playwright-core install chromium` and `npm run test:render` to exercise the browser-based interaction suite.
4. Record rights and authorship for every new model, texture, image or sound. Follow the [pet pack specification](docs/宠物素材规范.md) for contributions that can ship as JSON.
5. In PRs include a short test record and update `CHANGELOG.md` when user behavior changes. Use the issue template for platform bugs and do not attach settings, transcripts, tokens, real usernames or workspace paths.

Before proposing a release, follow the [release checklist](docs/RELEASE.md).
