# Lian Zhu / Personal Creative Portfolio

首页、七个项目详情页和策划文章均采用 HTML、CSS 和原生 JavaScript。无需 npm、构建步骤、数据库或后端服务。

## 本地启动

在本项目目录打开终端：

```powershell
python tools/preview.py
```

浏览器打开 <http://127.0.0.1:4173/>。停止服务按 `Ctrl+C`。

也可以右键运行 `Start-Preview.ps1`，或在 PowerShell 中执行 `./Start-Preview.ps1`。使用 HTTP 服务预览，以保证音频读取和偏好保存行为一致。

## 页面与目录

```text
site/                         唯一公开部署目录
  index.html                  首页、作品、个人介绍、经历与联系
  projects/shadow-factory/    暗影工厂，默认深色
  projects/magic-academy/     魔法学院，默认浅色
  projects/music/             音乐与声音，默认浅色
  projects/echo-room/         回声密室 ECHO ROOM，默认浅色
  projects/everyday-objects/  日常物件，默认浅色
  projects/qinhuai-lanterns/  秦淮灯彩，默认浅色
  projects/edm-library/       EDM Library，默认浅色
  writing/unheard/            《疑案追声》关卡设计拆解，含五关交互时间轴
  assets/                     WebP、MP3、真实波形、本地 Inter 及授权
  css/                        global / projects / animations
  js/                         main / gallery / animations / audio-player
tools/                        非公开的生成工具、素材映射与测试记录
CONTENT_TODO.md                非公开的内容与来源核实清单
DESIGN_SYSTEM.md               设计与交互规范
TEST_REPORT.md                 已执行的验证及边界
```

根目录和素材目录的独立预览 HTML 各自维护，默认简体中文。为避免重复保存大型素材，没有额外复制完整原始目录。

## 使用与维护

运行 `python tools/build_site.py` 重新生成页面。秦淮灯彩正文在 `tools/qinhuai-lanterns.html`，样式和脚本直接维护在项目页目录，构建从 `QinhuaiLantern/Qinhuai_Web_v2/qinhuai-lanterns/` 复制指定媒体文件。没有本地素材包时复用 site 中的网页素材。回声密室使用独立模板 `tools/echo-room.html`，由同一构建脚本生成。预览脚本支持 MP4 分段请求。

- 默认简体中文，忽略旧的 `portfolio-language`。主动切换英文后，通过站内页面链接的 `?lang=en` 参数保持英文。主题偏好仍保存到 `portfolio-theme`。未选择时使用各页面默认主题。
- 用普通链接打开即可恢复中文。清除 localStorage 中的主题偏好可恢复各页默认主题。
- 图片支持点击、Enter、关闭按钮、背景点击、Escape；关闭后焦点返回原图片入口。
- 渲染与灯光按钮可用 Tab 和 Enter 操作。
- 音乐页尝试自动播放一次，默认音量 18%，不循环。浏览器阻止时保留手动播放按钮。离开页面时停止并重置。
- 波形来自原始 WAV 的 PCM 数据，支持点击定位及左/右方向键、Home、End。为兼容不支持 HTTP Range 的基础静态服务，短 MP3 在浏览器中转换为 Blob 音源。
- 关闭 JavaScript 后，正文、项目导航、原图链接、全部通道图和浏览器原生音频控件仍可使用。交互筛选和偏好切换需要 JavaScript。
- 动画遵循 `prefers-reduced-motion`；不接管滚动。View Transition 与 CSS 视差仅作为渐进增强。

Writing 栏目使用独立的 `site/writing/<slug>/index.html` 作为文章源文件，构建时保留原页。新增文章时在 `tools/build_site.py` 的 `writing_index()` 列表中添加一项，按列表顺序自动编号。首页缩略图读取文章 `a.cue` 中的内联 SVG，`figure` 指定图示锚点，`explore` 可选。文章不计入精选作品编号。

修改页面时请编辑对应模板或 `tools/build_site.py` 后运行：

```powershell
python tools/build_site.py
```

此脚本仅使用 Python 标准库和现有素材映射，不是部署所需步骤。重新生成会覆盖 `site/` 下八个 HTML。新增项目时在 PROJECTS 注册中英文名，通过 page() 输出，正文使用 tr(en, zh)，图片和控件提供双语 alt 与 label 字段。

EDM Library 的双语正文在 `tools/edm-library.html`，样式和演示交互在 `site/projects/edm-library/edm.css` 和 `edm.js`。构建从 `EDM Library/EDM-Library/edm-library/assets/` 复制 9 张 WebP 和一份 demo.mp4，缺少素材包时复用站点内文件。首页入口由 `edm_feature()` 生成，仅引用封面。

`tools/asset-prepare.py` 是可选的原始素材提取工具，需要 Pillow 与 FFmpeg；字体来源及授权写在素材清单中。正常运行网站无需这些工具。新增项目时更新生成器的 `PROJECTS` 和首页入口，并沿用共享 CSS、双语字段与相对路径。

`tools/optimize_site.py --images` 使用 Pillow 生成 640 / 1280px 响应式图片，并把未使用的生成素材归档到 `tools/asset-unused/`；`--font` 使用 fontTools / Brotli 生成保留可变轴的拉丁字符与符号字体子集。之后运行 `tools/build_site.py` 更新 srcset。字体完整版本保留在非公开素材归档中。所有优化均针对副本。

`portfolio-site.zip` 包含 `site/` 中的公开文件，解压后即可用静态服务器运行或上传。内部文档与原始素材不包含在此部署包中。

## 部署

只部署 `site/` 的内容，不要发布项目根目录、履历、原型或 `tools/`。所有页面、字体、脚本和图片使用相对路径，支持站点子目录。

- GitHub Pages：将 `site/` 内容作为 Pages 发布内容，或在部署工作流中上传 `site/` 为 Pages artifact。无需打包命令。
- Cloudflare Pages：使用静态文件部署，将输出目录设为 `site`，不需要构建命令。也可以直接上传该目录内容。
- 其他静态托管：将 `site/index.html` 放在发布目录根部，并保持子目录关系。

当前生产站 <https://lian-zhu-portfolio.pages.dev/> 通过 GitHub 的 `main` 分支自动部署到 Cloudflare Pages。提交前请在本地完成构建，并将生成的网页与源文件一起提交。

## 内容与归属

公开邮箱使用履历提供的 `liamred@qq.com`。私人手机号、微信和简历原文件不在网站中。学院参考板保留在非公开资料目录；暗影工厂参考板按布局修复要求恢复为可展开的第三方视觉研究。作品封面与第三方资产归属在相应 Credits 中说明，进一步的记录整理见 `CONTENT_TODO.md`。
