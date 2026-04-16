# Demo_project

## Connecting to Bitbucket

You can host this project on Bitbucket alongside (or instead of) GitHub. Below are the steps for both HTTPS and SSH methods.

### Prerequisites

- A [Bitbucket](https://bitbucket.org/) account
- Git installed locally (`git --version` to verify)
- An empty repository created on Bitbucket (do **not** initialise it with a README)

### Option 1 — Add Bitbucket as a new remote

If you want to keep the existing GitHub remote **and** push to Bitbucket:

```bash
# Add Bitbucket as a second remote called "bitbucket"
# HTTPS
git remote add bitbucket https://bitbucket.org/<workspace>/<repo>.git

# — or SSH —
git remote add bitbucket git@bitbucket.org:<workspace>/<repo>.git

# Push the current branch to Bitbucket
git push -u bitbucket main
```

You can now push/pull from either remote:

```bash
git push origin main       # pushes to GitHub
git push bitbucket main    # pushes to Bitbucket
```

### Option 2 — Replace the existing remote with Bitbucket

If you want to move entirely to Bitbucket:

```bash
# Change the origin URL to point at Bitbucket
# HTTPS
git remote set-url origin https://bitbucket.org/<workspace>/<repo>.git

# — or SSH —
git remote set-url origin git@bitbucket.org:<workspace>/<repo>.git

# Verify the change
git remote -v

# Push to the new origin
git push -u origin main
```

### Option 3 — Clone directly from Bitbucket

If you are starting fresh from an existing Bitbucket repository:

```bash
# HTTPS
git clone https://bitbucket.org/<workspace>/<repo>.git

# — or SSH —
git clone git@bitbucket.org:<workspace>/<repo>.git
```

### Authentication

| Method | Setup |
|--------|-------|
| **HTTPS** | Bitbucket will prompt for credentials. You can use an [App Password](https://support.atlassian.com/bitbucket-cloud/docs/app-passwords/) instead of your account password. |
| **SSH** | Generate a key pair (`ssh-keygen -t ed25519`) and add the public key under **Bitbucket → Personal settings → SSH keys**. Test with `ssh -T git@bitbucket.org`. |

### Troubleshooting

- **Permission denied (publickey)** — Confirm your SSH key is added to Bitbucket and loaded by your SSH agent (`ssh-add -l`).
- **Repository not found** — Double-check the `<workspace>/<repo>` path matches what Bitbucket shows.
- **Two-factor / MFA errors over HTTPS** — Use an App Password rather than your account password.