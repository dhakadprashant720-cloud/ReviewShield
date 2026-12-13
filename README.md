# 🛡️ ReviewShield

Detect likely fake product reviews while you shop. ReviewShield pairs a TF-IDF + Linear SVM text classifier with a Flask REST API and a Chrome extension that badges reviews directly on Amazon and Flipkart pages.

![CI](https://github.com/dhakadprashant720-cloud/ReviewShield/actions/workflows/ci.yml/badge.svg)

## How it works

```
 Chrome extension ──(batch of review texts)──▶ Flask API ──▶ clean_text ─▶ TF-IDF ─▶ Linear SVM
   content.js  ◀──────(label + fake_score)───────  /predict/batch
```

1. `content.js` finds review text on the page and sends it to the background service worker.
2. `background.js` calls the API (`/predict/batch`) using the URL saved in the popup settings.
3. The API cleans the text, vectorizes it with the saved TF-IDF model, and scores it with the saved classifier.
4. Each review gets a ⚠ *Likely fake* or ✓ *Looks genuine* badge; the popup shows page totals.

## Model

Trained on a labeled fake-reviews dataset (~40k reviews, balanced classes). Results on a stratified 80/20 test split:

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| **Linear SVM (deployed)** | 0.8996 | 0.8998 | 0.8996 | 0.8997 |
| Logistic Regression | 0.8873 | 0.8947 | 0.8781 | 0.8863 |
| Naive Bayes | 0.8764 | 0.8805 | 0.8712 | 0.8759 |
| Random Forest | 0.8532 | 0.8683 | 0.8330 | 0.8503 |

> **Limitations.** The dataset is not included (size). The model learns the writing patterns of that dataset, so on real-world sites it is a *signal*, not proof. `fake_score` is a sigmoid of the SVM decision value, not a calibrated probability. Don't use it to accuse sellers or reviewers.

## Project structure

```
app/            Flask REST API (app.py)
extension/      Chrome extension, Manifest V3
src/            Config, cleaning, training + prediction pipelines
models/         Saved vectorizer + best model (+ comparison table)
notebooks/      EDA/preprocessing and model-training notebooks
tests/          API + pipeline tests
docs/           Deployment guide
Dockerfile, docker-compose.yml, render.yaml, Procfile, .github/workflows/
```

## Quick start

```bash
git clone https://github.com/dhakadprashant720-cloud/ReviewShield.git
cd ReviewShield
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
make test
make run            # API on http://localhost:5000
```

Or with Docker: `make docker` (API on http://localhost:5000).

### Load the extension

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select the `extension/` folder.
3. Open a product page on Amazon or Flipkart. Reviews are scanned automatically, or click the toolbar icon and **Scan this page**.
4. Anywhere else: select text, right-click, **Check selected text with ReviewShield**.

The default API URL is `http://localhost:5000`. After deploying, open the popup, go to **Settings**, enter your API URL (and key, if set), and save.

## API

| Method | Path | Body | Response |
|---|---|---|---|
| GET | `/health` | | `{"status":"ok"}` |
| POST | `/predict` | `{"text": "..."}` | `{"label","is_fake","fake_score"}` |
| POST | `/predict/batch` | `{"reviews": ["...", "..."]}` (max 200) | `{"results": [...]}` |

```bash
curl -X POST localhost:5000/predict -H 'Content-Type: application/json' \
  -d '{"text":"Great product great price highly recommend to everyone"}'
```

Environment variables: `REVIEWSHIELD_API_KEY` (optional; if set, requests need an `X-API-Key` header), `CORS_ORIGINS` (comma separated, default `*`), `PORT`, `WEB_CONCURRENCY`, `LOG_LEVEL`.

## Retraining

Place the dataset at `data/raw/fake_reviews_dataset.csv` (columns: `text`, `label` with 1 = fake), then:

```bash
make train
```

This re-fits the vectorizer, compares four models, and overwrites `models/`. Keep the scikit-learn version pinned in `requirements.txt` consistent between training and serving.

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Render, Docker on a VPS, and publishing the extension to the Chrome Web Store.

## Known limitations

- Review selectors for Amazon and Flipkart live in `SITES` at the top of `extension/content.js`. Sites change their markup, so they may need occasional updates.
- English-only text cleaning (non a-z characters are stripped).

## Author

**Prashant Dhakad**: [GitHub](https://github.com/dhakadprashant720-cloud) · [Portfolio](https://dhakadprashant720-cloud.github.io/portfolio/) · [LinkedIn](https://linkedin.com/in/prashant-dhakad)

Licensed under the [MIT License](LICENSE).
