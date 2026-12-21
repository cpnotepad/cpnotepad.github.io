# NotepadCP website / 官网源码

A dependency-free bilingual static site. From the repository root, run `python3 -m http.server 8008 --bind 127.0.0.1` and open `http://127.0.0.1:8008/` (English) or `http://127.0.0.1:8008/zh-cn.html` (简体中文). Previewing directly from the working tree also works.

零依赖静态页面，不需要编译。页面复用仓库里的应用图标和中英文真实截图。预览或部署时，请以仓库根目录为站点根，保留 `index.html`、`zh-cn.html`、`style.css`、`assets/`、`docs/screenshots/` 和 `updates/` 的相对位置。下载以 GitHub Releases 为准；`updates/` 仅用于托管经 Ed25519 签名的 Windows x64 更新元数据与直连校验包，本站不包含统计脚本。
