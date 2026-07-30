# Convertly — Free File Converter (MVP)

Free, no-signup file conversion tool. Monetization model: Google AdSense once
there's real traffic. Built with FastAPI (backend) + plain HTML/JS (frontend).

## What's working right now
- **Image → Text (OCR)** — using Tesseract
- **PDF → Word** — using pdf2docx
- **Image → PDF** — using img2pdf
- **PDF → Images** — using PyMuPDF, returns a zip of PNGs

All four were tested end-to-end and work.

## Run it locally

**1. Backend**
```bash
cd backend
pip install -r requirements.txt --break-system-packages
python3 main.py
```
This starts the API on `http://localhost:8000`.

**2. Frontend**
Just open `frontend/index.html` directly in your browser (double-click it,
or use VS Code's Live Server extension). It's already pointed at
`http://localhost:8000`.

## Project structure
```
pdf-converter-saas/
├── backend/
│   ├── main.py          # FastAPI app + all endpoints
│   ├── converters.py     # actual conversion logic
│   └── requirements.txt
├── frontend/
│   └── index.html        # single-page UI, no build step needed
└── README.md
```

## Before this can make ad money, in order:

1. **Deploy the backend** — Render or Railway free tier to start. You'll
   need to raise the file upload size limit and add a request timeout.
2. **Deploy the frontend** — Vercel or Netlify (free), point `API_URL` in
   `index.html` at your deployed backend URL instead of localhost.
3. **Give each converter its own URL** (`/pdf-to-word`, `/image-to-text`,
   etc.) instead of one page with tabs — this is critical for Google to
   index each conversion type separately. Right now the tabs are fine for
   testing, but rework this before launch.
4. **Add basic SEO** — proper `<title>`, meta description per page,
   sitemap.xml, and submit to Google Search Console.
5. **Apply for Google AdSense** — needs the site live with real content for
   some time first; approval can take days to weeks. Apply early.
6. **Cleanup job** — right now converted files sit in the OS temp folder.
   Add a scheduled task (cron or APScheduler) that deletes anything older
   than ~1 hour, so you don't quietly fill up disk space.
7. **Rate limiting** — add basic per-IP rate limits (e.g. via `slowapi`)
   before this is public, so one person can't hammer your server.

## Known limitations to fix before launch
- CORS is wide open (`allow_origins=["*"]`) — fine for local dev, lock this
  down to your real frontend domain before deploying.
- No file size limit yet — add one (e.g. reject files over 20MB) or a
  single large upload could crash the server.
- pdf2docx works best on text-based PDFs; scanned/image-based PDFs will
  convert but may look rough — worth mentioning on the page so users aren't
  surprised.
