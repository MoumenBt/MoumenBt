# Installation

1. Open https://github.com/moumenbt/moumenbt (create a public repository named `moumenbt` if it does not exist).
2. Copy `README.md`, `assets/`, `scripts/`, and `.github/` into the repository root, preserving paths. Do not copy INSTALL.md unless desired. Enable showing hidden files when copying `.github/`.
3. Replace YOUR-LINKEDIN-HANDLE in README.md with your actual handle. Review the public email address before publishing.
4. Commit and push. The banner and cards work immediately. The SVG arm and monitor indicator use SVG animation, which may depend on the viewer.
5. In GitHub open Actions → Update pixel studio → Run workflow. The daily workflow refreshes the terminal with recent public events and the calendar using GitHub API data. GitHub may require enabling Actions, and repository or organization policy must allow the workflow to write repository contents. If the GraphQL request fails because the default token has insufficient access, you may need to configure a suitable GitHub token as a repository secret and reference it in the workflow. Never put tokens directly in README or source code.

Initial activity is marked as awaiting first sync, not a measured zero. The room is a custom illustration (no live weather). Project descriptions are static, with clickable links; they do not dynamically track stars. The workflow updates the activity artwork only. No GitSkins subscription is required. The stack icons and badges use third-party public image services.
