# 验证记录

## Shadow Factory 定向修复复测

本次仅修改 Shadow Factory 第 03–05 节结构与 Music 的 Futurising Music 入口。首页、魔法学院、共享导航、字体、颜色、动画和交互脚本未变更；暗影工厂其他章节内容逐段对比一致。

- 实际启动静态服务器，通过 Edge 查看原始 HTML 原型与修改后页面。
- 在 1440 / 1920px 验证运输梯 5:7 双栏、三个独立制作阶段、全宽白模以及三列灯光。768px 阶段与灯光为两列，390px 全部重排单列。
- 检查中英文和深浅主题，无横向溢出或标题裁切；灯光图片宽高一致，作品通过 contain 完整展示。
- 第三方参考板折叠/展开、相关图片放大、Escape 关闭及焦点恢复、滚动揭幕均通过；第 06 节渲染通道切换保留。
- Futurising Music 三个入口（发行条目的厂牌名、厂牌标题、官网按钮）均为 `https://futurisingmusic.com/`，带 `_blank` 和 `noopener noreferrer`。实际点击新标签页加载成功，标题为 Futurising Music。
- 个人 Beatport 的两个入口保持原地址；其他厂牌链接未更改；Solar System 的歌曲试听继续使用原 Apple Music 链接，厂牌筛选功能正常。
- 相关页面无 JavaScript 异常或失败本地请求。静态检查通过。
- 对照图片与结果：`tools/refinement-qa/`；执行脚本：`tools/check_refinement.cjs`。

图片对应关系已明确：FIG.09/10/11 使用原型明确标记的 step0 / step1 / step2 独立图片，未使用竖向阶段汇总图；FIG.12 使用 Fortress/白膜2.png 的优化副本；FIG.13/14/15 分别对应灯光迭代1.png、灯光迭代2.png、主图.png。未修改原始图片。

没有找到请求中命名的五张 current/reference 对照截图；用户指定的 Fortress 目录提供的是原始素材。本次使用原始 HTML 的实际浏览器渲染进行视觉对照，没有猜测截图或阶段对应关系。

本次文件清单：

- `site/projects/shadow-factory/index.html`：第 03–05 节结构。
- `site/projects/music/index.html`：Futurising Music 的三个入口。
- `site/css/projects.css`：仅匹配新增 Shadow Factory 专用类的布局样式。
- `site/assets/images/shadow-embedded-step0.webp`、`shadow-embedded-step1.webp`、`shadow-embedded-step2.webp`、`shadow-reference.webp`：从已保留素材恢复的副本。
- `tools/build_site.py`、`tools/assets-manifest.json`：同步生成模板和素材对应关系，避免重新生成时回退。
- `tools/check_refinement.cjs`、`tools/refinement-baseline.json`、`tools/refinement-qa/*`、`tools/static-results.json`：验证脚本、基线、截图与结果。
- `README.md`、`CONTENT_TODO.md`、`TEST_REPORT.md`：同步参考板的展示状态和本次记录。
- `portfolio-site.zip`：同步最新公开网站文件。

## 初版全站验证

验证日期：2026-11-29。环境：Windows、Microsoft Edge / Chromium、普通 Python 静态 HTTP 服务。没有执行线上部署。

## 页面与交互

- 四页 × 1920 / 1440 / 1280 / 768 / 390px × 中英文，共 40 组布局检查通过，无横向溢出。
- 默认主题正确；跨页语言与主动主题偏好保持一致。
- 所有页面图片成功解码，未发现重复 HTML ID。
- 图片查看器打开、Tab 焦点限制、Escape 关闭与触发焦点恢复通过。
- 所有渲染通道与灯光方案切换通过，每组仅显示当前选择。
- 音乐播放、暂停、音量、点击波形定位、方向键及 Home / End 定位通过；默认音量 18%，loop 为 false。
- 厂牌筛选通过：DRAGON X 2 首，Futurising Music 1 首，全部 6 首。
- 手机导航展开与 Escape 关闭通过。
- JavaScript 禁用时，四页标题、导航、图像与浏览器原生音频控件可用，手机布局无溢出。
- 最终核心浏览器测试中，JavaScript 控制台异常 0，本地请求失败 0。
- 静态检查覆盖 4 个 HTML、340 个资源与锚点引用，无缺失引用或依赖网站根路径的资源。
- 公开正文扫描未发现内部待核实备注、私人手机号、微信、Base64 图片或音频。

完整结果：`tools/qa-results.json`、`tools/static-results.json`。截图在 `tools/qa-*.png`。

增强与异常场景复测也已通过：四页正常动效逐项揭幕、四页深浅主题的桌面与手机布局、本地字体加载、浏览器阻止自动播放后的手动播放、片段只播放一次、pagehide 停止并归零、模拟音频 404 后的错误提示与重试恢复。记录见 `tools/enhancement-results.json`。修复了媒体 pause 事件覆盖错误提示的问题。

## 性能与基础可访问性

最终首页 Lighthouse 移动模拟结果：

| 指标 | 结果 |
| --- | --- |
| Performance | 92 |
| Accessibility | 100 |
| Best Practices | 100 |
| SEO | 100 |
| First Contentful Paint | 1.1 s |
| Largest Contentful Paint | 3.0 s |
| Total Blocking Time | 170 ms |
| Cumulative Layout Shift | 0 |
| Speed Index | 1.2 s |

报告：`tools/lighthouse-home.json`。这些为本地服务上的一次实验室测量，使用 Lighthouse 默认移动网络 / CPU 模拟，不代表真实用户统计。基础 Python 服务没有生产级压缩和长期缓存。性能评分由优化前约 80 提升至 92；本轮保留动画和作品清晰度。

首屏字体由约 352 KB 减至 149 KB；移动模拟选择约 118 KB 的工厂响应式图片。图片均使用真实素材，图像转换未生成或虚构细节。纯站点不包含 npm 依赖。

## 验证边界

- 浏览器功能测试以 Edge 为准；没有声称完成真实 iOS Safari、Android 或 Firefox 的设备测试。
- 外部发行平台链接沿用提供资料，本轮未逐一核验平台内容、登录状态或地区可访问性。
- 署名、参考板、榜单支持档案和未来内容整理事项见 `CONTENT_TODO.md`。
- 所有原始 HTML、原始素材目录与履历文档保留；新的正式文件位于 `site/`。

## 复查命令

```powershell
python tools/verify_site.py
```

`tools/check_site.cjs` 和 `tools/check_enhancements.cjs` 为开发时使用的 Playwright 测试，当前引用此机器的 Codex 捆绑运行库，服务地址为 `127.0.0.1:4174`。若换机器运行，需调整测试库路径和端口；这些文件不是网站运行依赖。
