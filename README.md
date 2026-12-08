# Dr. Suniti Memorial Clinic website

Static copy of the clinic homepage. Use this repo when WordPress.com hosting ends. The files here are the whole site: open `index.html` and it runs with the pictures in `assets/`. No database, no WordPress, no paid host.

| | |
|---|---|
| Live site today | https://sunitimc.com (WordPress.com) |
| This copy, already online | https://icec-infotech.github.io/sunitimc/ |
| This repo | https://github.com/icec-infotech/sunitimc |
| GitHub account | `icec-infotech` |
| Working copy on the Mac | `/Users/eloelo/Projects/sunitimc-static` |
| WordPress admin | https://sunitimc.com/wp-admin/ (user `drritbodhss`) |
| Domain manager | https://wordpress.com/domains/manage/sunitimc.com |

WordPress.com is only the current host. The domain `sunitimc.com` was registered there for 10 years (paid 7 Oct 2026, together with 1 year of the Personal hosting plan). When the hosting plan ends, keep the domain. Do not let the name expire with the plan. Move DNS as written below, and this GitHub copy becomes the public site.

## What is in the repo

- `index.html` — the full homepage (clinic, doctors, drug store, hours, map, stock QR).
- `assets/` — photos, fonts, CSS, and the stock QR image `stock-price-list-qr.png`.
- `tools/build.py` — optional. While WordPress is still up, this downloads https://sunitimc.com and rewrites it into `index.html` plus `assets/`. After WordPress is gone, do not run it. Edit `index.html` by hand.

`_work/` is local scratch and is not published.

## Change the page now

Edit `index.html` in this repo and push `main`. GitHub Pages publishes the repository root. The mirror updates at https://icec-infotech.github.io/sunitimc/ within about a minute.

```bash
cd /Users/eloelo/Projects/sunitimc-static
git add -A
git commit -m "Describe the change"
git push origin main
```

The same text is also stored in WordPress as page ID 1 (one HTML block, theme Assembler). A change made only on GitHub does not change sunitimc.com, and a change made only in WordPress does not change GitHub, until you copy it across.

To refresh GitHub from the live WordPress page while WordPress still exists:

```bash
python3 tools/build.py
git add -A && git commit -m "Refresh static copy from WordPress" && git push origin main
```

That command overwrites `index.html`. Run it only when WordPress is the copy you want to keep. `python3 tools/build.py --live` is the same snapshot, but it writes canonical links for `https://sunitimc.com/` and allows Google to index the file. Use `--live` once, in the cutover below, not for ordinary edits.

## Medicine stock (QR does not change)

The QR code and the “Open Live Stock” button use one permanent address:

https://script.google.com/macros/s/AKfycbxQ9h8syJFn0KRRHrM9s5VpBl0TZqdcN9ZqnhPMquMUKTFb_v4yNdk_VGkGDRg9kpWR/exec

That Apps Script is **Suniti Clinic Live Stock Router**, owned by `abhinav.anand@online.bits-pilani.ac.in`.

- Script: https://script.google.com/home/projects/1zJ24NoqY2Fh59HnDFmwQ-XyVtHSGUcnWdrtWKu6F41N--AlzXNeoVcyC/edit
- Drive folder: https://drive.google.com/drive/folders/1E2YcDtYOGwYNjlzbNJwvsUHW_I5MzsxI (`Suniti_Clinic_Stock`)

To publish a new price list: open that folder, delete the old Excel file, upload the new `.xlsx` (any filename). The QR, the button, and the sheet embedded on the page all open the newest file. Do not generate a new QR and do not edit the website for a normal stock update.

`?mode=json` returns the latest file’s links. `?mode=preview` is the embed. The printed QR image is `assets/stock-price-list-qr.png` and also `/Users/eloelo/Downloads/sunitimc-stock-price-list-qr.png`.

## When WordPress hosting ends — make sunitimc.com serve these files

1. Confirm https://icec-infotech.github.io/sunitimc/ looks right.
2. From this folder run `python3 tools/build.py --live` only if you still want one last copy of the WordPress page. Otherwise keep the `index.html` already in git.
3. Create a file named `CNAME` in the repo root containing exactly `sunitimc.com` and push `main`.
4. GitHub → this repo → Settings → Pages. Custom domain: `sunitimc.com`. After the certificate exists, turn on Enforce HTTPS.
5. In WordPress.com domain DNS for `sunitimc.com`, leave the name registered and set only these records. Remove the old WordPress A / CNAME records that pointed at WordPress.

| Type | Name | Value |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `icec-infotech.github.io` |

6. Wait until https://sunitimc.com opens this same homepage. DNS can take from a few minutes up to a few hours. GitHub issues the padlock after it can see those records.

No Hostinger plan and no new WordPress plan is required. GitHub Pages is the host. The only thing that must stay paid is the domain name itself, renewed wherever it is registered (today: WordPress.com).

If the domain is later moved to another registrar, repeat the same five DNS rows there and keep the `CNAME` file in this repo. One GitHub Pages site can use only one custom domain, so do not also attach `sunitimc.com` to a different repo.
