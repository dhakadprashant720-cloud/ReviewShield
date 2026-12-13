# Deployment guide

The extension needs a publicly reachable HTTPS API. Pick one option below.

## Option A: Render (free tier, fastest)

1. Push this repo to GitHub.
2. In Render: **New + → Blueprint**, select the repo. `render.yaml` provisions a Docker web service and generates `REVIEWSHIELD_API_KEY`.
3. After the deploy finishes, check `https://<your-service>.onrender.com/health`.
4. Copy the generated key from the service's **Environment** tab.
5. In the extension popup → **Settings**, enter the service URL and key, then **Save**. Chrome asks for permission to contact that host; allow it.

Free instances sleep when idle, so the first request after a pause can take about 30 to 60 seconds.

## Option B: Docker on any VPS

```bash
git clone https://github.com/dhakadprashant720-cloud/ReviewShield.git && cd ReviewShield
echo "REVIEWSHIELD_API_KEY=$(openssl rand -hex 24)" > .env
docker compose up -d --build
```

Put a reverse proxy with TLS in front (Caddy example):

```
api.example.com {
    reverse_proxy localhost:5000
}
```

Chrome extensions can only call HTTPS endpoints (plain HTTP works only for localhost).

## Option C: Prebuilt image from GitHub Container Registry

Pushing a tag such as `v1.0.0` triggers `.github/workflows/docker-publish.yml`, which publishes `ghcr.io/<owner>/reviewshield`. Run it with:

```bash
docker run -d -p 5000:8000 -e REVIEWSHIELD_API_KEY=changeme ghcr.io/<owner>/reviewshield:v1.0.0
```

## Publishing the extension

1. `make extension` creates `dist/reviewshield-extension.zip` (CI also uploads it as an artifact).
2. Register at the [Chrome Web Store developer dashboard](https://chrome.google.com/webstore/devconsole) (one-time fee).
3. Upload the zip, add screenshots, a description, and a privacy policy. State clearly that review text is sent to your API for analysis.
4. Because users supply their own API URL, justify the optional host permissions in the review form.

## Security notes

- Set `REVIEWSHIELD_API_KEY` for any public deployment. Note that a key stored inside an extension can be extracted by its user, so treat it as light abuse protection, not real authentication.
- Restrict `CORS_ORIGINS` if you expose the API to browsers directly. The extension itself is not affected by CORS because its service worker uses host permissions.
- Request size limits (200 reviews, 5000 characters each) are configured in `config/config.yaml`.
