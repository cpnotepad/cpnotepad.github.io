# NotepadCP website / 官网源码

A dependency-free bilingual static site. From the repository root, run `python3 -m http.server 8008 --bind 127.0.0.1` and open `http://127.0.0.1:8008/` (English) or `http://127.0.0.1:8008/zh-cn.html` (简体中文).

零依赖静态页面，不需要编译。页面复用仓库里的应用图标和中英文真实截图。预览或部署时，请以仓库根目录为站点根，保留 `index.html`、`zh-cn.html`、`style.css`、`assets/`、`docs/screenshots/` 和 `updates/` 的相对位置。下载以 GitHub Releases 为准；`updates/` 仅用于托管经 Ed25519 签名的 Windows x64 更新元数据与直连校验包，本站不包含统计脚本。

## Search and release checks

The canonical English URL is https://notepadcp.com/ and the Simplified Chinese URL is https://notepadcp.com/zh-cn.html. Serve the HTML directly. Keep localized titles, descriptions, social previews, language alternates and the canonical URLs in sync; only canonical pages belong in the sitemap. Run `python3 _checks/seo.py` before publishing. On a desktop release, update the named release and direct download links in both pages together, and compare them to the official release assets.

The signed Windows updater is not a website navigation link. Do not rewrite URLs or signatures inside `updates/` as part of an SEO change.
