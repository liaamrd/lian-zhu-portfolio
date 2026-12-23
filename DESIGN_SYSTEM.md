# Design System

## 方向

Swiss-inspired digital exhibition of space, interaction and sound。面向创意行业的个人作品集：编辑式结构、非对称网格、紧凑大标题、留白、细线和真实作品。

设计参数：布局变化 8 / 动效 6 / 信息密度 3。按照用户明确要求使用 Inter、章节编号、箭头反馈和局部深色音乐区域；不采用组件框架、GSAP、图标依赖或生成作品图。

## 色彩

| Token | 浅色 | 深色 | 用途 |
| --- | --- | --- | --- |
| `--bg` | `#F6F6F3` | `#171717` | 页面背景 |
| `--panel` | `#EAEAE6` | `#242424` | 图片与辅助容器 |
| `--ink` | `#171717` | `#F6F6F3` | 主文本 |
| `--red` | `#E30613` | `#E30613` | 品牌信号、图形、选中边线 |
| `--accent-text` | `#C80512` | `#FF5660` | 提高对比度的红色文本 |
| `--muted` | `#656560` | `#B3B3AD` | 小字号辅助信息 |
| `--line` | `#C6C6C0` | `#484844` | 分隔线 |

原始辅助灰 `#8D8D88` 不作为浅色背景上的小正文颜色。音乐入口和播放器是有明确用途的固定深色区域。普通正文维持页面主题。

## 字体与网格

- 本地 Inter Variable，含 optical-size axis；`font-optical-sizing: auto` 用于 Display 标题。
- Hero 700–800，章节标题 700，正文 400–500。中文回退 Noto Sans SC、Microsoft YaHei、系统 sans-serif；数字与技术说明使用系统 monospace。
- 正文 16–19px，次级信息 13–14px。移动端正文至少 16px，少量图片说明和技术元数据为 12–13px。
- 桌面容器约 56–80px 水平边距，最大 1760px；平板 32px，手机 18px。
- 首页按 1+2+3+1 排列。主项目占满首行，回声密室与秦淮灯彩并排，魔法学院、音乐和日常物件按 3:3:4 等高排列。EDM Library 沿用同一网格，文字占首列，封面跨后两列。小屏重排为单列。
- 桌面章节间距 104px，平板 76px，手机 56px。容器直角，无卡片投影。
- 图片展示使用原比例和 `object-fit: contain`，明确宽高。只有轻微 hover 放大和渐进增强视差，不裁切作品的关键结构。
- 项目编号由 `tools/build_site.py` 的 `PROJECTS` 顺序生成，与首页及相邻项目导航一致。章节编号只表示各页内部顺序。

## 动效

| 场景 | 实现 | 节奏 |
| --- | --- | --- |
| Hero | CSS 标题逐行揭幕、导航与介绍渐显 | 0.6–0.85s，第二行延迟 0.13s |
| 滚动内容 | Intersection Observer 单次触发 | 位移 28px、opacity，0.8s |
| 图片 | 轻微缩放及位移入场 | 1s |
| 时间线 | transform scaleX + opacity | 0.8s |
| 成果数字 | requestAnimationFrame | 0.8s，结束后停止 |
| 大图视差 | CSS view timeline | 仅桌面、支持时启用 |
| Hover | 图像 1.025 倍，箭头 4px | 0.25–0.8s |
| 页面导航 | 原生跨文档 View Transition | 0.18–0.35s；不支持时正常导航 |

动画只作为增强层。正文默认可见，JavaScript 初始化成功后才加入待揭幕状态。减少动态效果模式保留正确的标题分行、布局与内容。没有持续 JS 滚动监听、滚动劫持或加载遮罩。

## 交互与可访问性

使用语义化链接、按钮、表单控件、`dialog` 和标题。按钮有 hover、active、focus-visible。筛选和通道控件使用 aria-pressed。图片查看器锁定 Tab 焦点并恢复触发焦点。移动导航带 aria-expanded 与 Escape 关闭。

语言覆盖正文、按钮、说明、替代文本、主要控件标签和播放状态。作品名、品牌名和软件专有名词保持原名。主题在 head 中提前读取，减少跨页闪烁。localStorage 不可用时控件仍在当前页工作。

层级：正文默认层；导航 z-index 3；跳转正文链接 z-index 5；图片查看器使用原生 top layer。

## 素材

全部作品来自提供的原始文件。WebP 最大边约 2200px；保留透明通道与原始高清文件，并提供 640 / 1280px 响应式版本。图片查看器打开大尺寸版本。音频使用 192kbps MP3，真实波形从原始 44.1kHz 双声道 WAV 计算。无外部字体、埋点或第三方嵌入请求。

字体来源：Inter 官方仓库，SIL Open Font License，授权副本在 `site/assets/fonts/Inter-LICENSE.txt`。公开 WOFF2 为拉丁字符与符号子集，保留 weight / optical-size 可变轴，约 149 KB；原始完整字体约 352 KB，存于非公开归档。
