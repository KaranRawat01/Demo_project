# Demo_project

## Connecting to Bitbucket

This guide covers how to connect this project to [Bitbucket Cloud](https://bitbucket.org/). Whether you want to mirror the repo, move entirely to Bitbucket, or start fresh — everything you need is below.

---

### Table of Contents

1. [Prerequisites](#prerequisites)
2. [Creating a Repository on Bitbucket](#creating-a-repository-on-bitbucket)
3. [Authentication Setup](#authentication-setup)
4. [Option 1 — Add Bitbucket as a Second Remote](#option-1--add-bitbucket-as-a-second-remote)
5. [Option 2 — Replace the Existing Remote](#option-2--replace-the-existing-remote)
6. [Option 3 — Clone Directly from Bitbucket](#option-3--clone-directly-from-bitbucket)
7. [Mirror / Sync Between GitHub and Bitbucket](#mirror--sync-between-github-and-bitbucket)
8. [Bitbucket Pipelines (CI/CD)](#bitbucket-pipelines-cicd)
9. [Branch Permissions and Workflow](#branch-permissions-and-workflow)
10. [Troubleshooting](#troubleshooting)

---

### Prerequisites

- A [Bitbucket Cloud](https://bitbucket.org/) account (free tier is fine)
- Git 2.x+ installed locally — verify with `git --version`
- A Bitbucket **workspace** (created automatically with your account, or create one at **Bitbucket → Workspaces → Create workspace**)

---

### Creating a Repository on Bitbucket

1. Go to [bitbucket.org](https://bitbucket.org/) and log in.
2. Click the **+** button in the left sidebar → **Repository**.
3. Select your **Workspace** and enter a **Repository name** (e.g. `Demo_project`).
4. Set the access level to **Private** or **Public** as needed.
5. **Do not** check "Include a README" or add a `.gitignore` — this avoids merge conflicts when pushing an existing project.
6. Click **Create repository**.
7. Copy the repository URL (HTTPS or SSH) from the setup page.

---

### Authentication Setup

Set up authentication **before** running any `git push` or `git clone` commands.

#### SSH (recommended)

```bash
# 1. Generate a key pair (skip if you already have one)
ssh-keygen -t ed25519 -C "your_email@example.com"

# 2. Start the SSH agent and add your key
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# 3. Copy the public key
cat ~/.ssh/id_ed25519.pub
```

Then add the key in Bitbucket:

1. **Avatar (bottom-left)** → **Personal settings** → **SSH keys** → **Add key**
2. Paste the public key and save.

Verify the connection:

```bash
ssh -T git@bitbucket.org
# Expected: "authenticated via ssh key."
```

#### HTTPS with App Passwords

Bitbucket Cloud does not accept your account password for Git operations. Use an **App Password** instead:

1. **Avatar** → **Personal settings** → **App passwords** → **Create app password**
2. Give it a label (e.g. `git-cli`) and grant at minimum: **Repositories → Read** and **Repositories → Write**.
3. Copy the generated password.

When Git prompts for credentials, enter your Bitbucket **username** and the **App Password** as the password.

To avoid repeated prompts, cache the credentials:

```bash
# Cache credentials in memory for 1 hour (3600 seconds)
git config --global credential.helper 'cache --timeout=3600'
```

---

### Option 1 — Add Bitbucket as a Second Remote

Keep the existing GitHub remote **and** push to Bitbucket:

```bash
# Add Bitbucket as a remote named "bitbucket"
# Using SSH:
git remote add bitbucket git@bitbucket.org:<workspace>/<repo>.git

# Or using HTTPS:
git remote add bitbucket https://bitbucket.org/<workspace>/<repo>.git

# Push all branches and tags to Bitbucket
git push -u bitbucket main
git push bitbucket --tags
```

Now you can push and pull from both remotes independently:

```bash
git push origin main       # → GitHub
git push bitbucket main    # → Bitbucket

git pull origin main       # ← GitHub
git pull bitbucket main    # ← Bitbucket
```

---

### Option 2 — Replace the Existing Remote

Move entirely from GitHub to Bitbucket:

```bash
# Update the origin URL
# Using SSH:
git remote set-url origin git@bitbucket.org:<workspace>/<repo>.git

# Or using HTTPS:
git remote set-url origin https://bitbucket.org/<workspace>/<repo>.git

# Verify the change
git remote -v

# Push everything to the new origin
git push -u origin --all
git push origin --tags
```

---

### Option 3 — Clone Directly from Bitbucket

Starting fresh from an existing Bitbucket repository:

```bash
# Using SSH:
git clone git@bitbucket.org:<workspace>/<repo>.git

# Or using HTTPS:
git clone https://bitbucket.org/<workspace>/<repo>.git

# Move into the cloned directory
cd <repo>
```

---

### Mirror / Sync Between GitHub and Bitbucket

To keep both remotes in sync automatically on every push, add a second push URL to `origin`:

```bash
# Current origin already points to GitHub
git remote set-url --add --push origin https://github.com/<user>/<repo>.git
git remote set-url --add --push origin git@bitbucket.org:<workspace>/<repo>.git

# Verify — you should see two push URLs
git remote -v
```

Now a single `git push origin main` pushes to **both** GitHub and Bitbucket simultaneously.

---

### Bitbucket Pipelines (CI/CD)

Bitbucket has built-in CI/CD via **Pipelines**. To enable it, add a `bitbucket-pipelines.yml` file to the repository root:

```yaml
image: node:20

pipelines:
  default:
    - step:
        name: Build and Test
        caches:
          - node
        script:
          - npm install
          - npm test
```

Then:

1. Go to your repo on Bitbucket → **Repository settings** → **Pipelines** → **Settings** → toggle **Enable Pipelines**.
2. Commit and push `bitbucket-pipelines.yml` — the pipeline runs automatically.

For more details see the [Pipelines documentation](https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/).

---

### Branch Permissions and Workflow

Protect important branches in Bitbucket:

1. **Repository settings** → **Branch permissions** → **Add a branch permission**.
2. Select the branch pattern (e.g. `main`).
3. Configure restrictions:
   - Require **pull requests** before merging
   - Set a minimum number of **approvals**
   - Prevent **direct pushes**
   - Require **passing builds** (needs Pipelines enabled)

---

### Troubleshooting

| Problem | Solution |
|---------|----------|
| **Permission denied (publickey)** | Confirm your SSH key is added to Bitbucket and loaded by the agent (`ssh-add -l`). Run `ssh -vT git@bitbucket.org` for debug output. |
| **Repository not found (404)** | Verify the `<workspace>/<repo>` path exactly matches what Bitbucket shows on the repo page. |
| **Password authentication failed (HTTPS)** | Use an [App Password](https://support.atlassian.com/bitbucket-cloud/docs/app-passwords/), not your account password. |
| **Remote already exists** | Run `git remote -v` to inspect, then `git remote remove <name>` before re-adding. |
| **Push rejected — non-fast-forward** | Pull the latest changes first: `git pull --rebase origin main`, then push again. |
| **Large file errors** | Bitbucket has a 2 GB repo soft limit. For large binaries, consider [Git LFS](https://www.atlassian.com/git/tutorials/git-lfs). |

---

### Useful Links

- [Bitbucket Cloud Documentation](https://support.atlassian.com/bitbucket-cloud/)
- [Set up an SSH key](https://support.atlassian.com/bitbucket-cloud/docs/set-up-an-ssh-key/)
- [App Passwords](https://support.atlassian.com/bitbucket-cloud/docs/app-passwords/)
- [Bitbucket Pipelines](https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/)
- [Repository permissions](https://support.atlassian.com/bitbucket-cloud/docs/grant-repository-access-to-users-and-groups/)