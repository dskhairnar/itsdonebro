# Website deploys (Vercel)

`.github/workflows/website-deploy.yml` deploys `apps/website`:

- **PR** → preview deployment + URL commented on the PR
- **push to main** → production deployment

## One-time setup

```bash
# from the repo root (not apps/website)
pnpm dlx vercel link           # creates .vercel/project.json with IDs
# then in Vercel project settings set Root Directory = apps/website
```

Then add GitHub repo secrets:

| Secret | Where to find it |
|---|---|
| `VERCEL_TOKEN` | vercel.com → Account Settings → Tokens |
| `VERCEL_ORG_ID` | `.vercel/project.json` → `orgId` |
| `VERCEL_PROJECT_ID` | `.vercel/project.json` → `projectId` |

Alternative: connect the repo in the Vercel dashboard (Root Directory
`apps/website`, Framework Next.js, Install `pnpm install`) and delete the
workflow — dashboard Git integration deploys on push natively.
