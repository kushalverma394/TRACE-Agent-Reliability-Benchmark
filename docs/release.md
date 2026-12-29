# Publication checklist

The publication tree intentionally excludes the personal application materials. Check your rights, attribution and applicable university rules before choosing a license. Keep the AI contribution statement. A public repository by itself cannot establish prior independent leadership.

From the parent of a fresh extraction, after deciding to publish, run the following with Git and the GitHub CLI installed. The commands create a private remote. The last command is a separate, optional public visibility change. Choose a different slug if it already exists.

```bash
cd TRACE
git init -b main
git add .
git diff --cached --stat
git commit -m "Release TRACE synthetic evidence selection pilot"
gh auth login
gh repo create trace-financial-evidence --private --source=. --remote=origin --push
gh repo view --web
```

After reviewing the remote contents and rights, make the repository public if desired.

```bash
gh repo edit --visibility public --accept-visibility-change-consequences
```
