# Angular guide

Tests are in the [QA module](QA.md). Look up the current Angular documentation before using a new API.

**Build**
- Versions are fixed in `package-lock.json`; install with `npm ci`. State the Node version in the README.
- Standalone components, lazy routes, strict TypeScript and strict templates. Size budgets are set in `angular.json`.
- Start with [the workflow](ci.yml).

**Security**
- Everything in the web app is public. It holds no secret.
- Do not switch off the built-in protection (`bypassSecurityTrust…`, `innerHTML` with text of people).
- The token goes only to the API of the product. Guards improve the experience; the server protects.

**Deployment**
- Static files behind HTTPS and a CDN. `index.html` is not cached, files with a hash are cached long.
- Unknown addresses return `index.html`. Set a Content-Security-Policy and the usual security headers.
- Roll back by publishing the previous build.
