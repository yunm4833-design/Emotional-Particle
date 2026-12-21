# Emotional Particle

[English](README.md) · [0.7.0 预览版构建](https://github.com/yunm4833-design/Emotional-Particle/actions/runs/50477022116) · [0.6.3 发布页](https://github.com/yunm4833-design/Emotional-Particle/releases/tag/v0.6.3-rc1)

把一条贝斯切成细碎跳动的节奏，把一段和弦拉成漂浮的声场，或是冻结一个音符，让它在左右声道之间散开。**Emotional Particle** 是一款实时颗粒音频效果器，支持 **macOS 的 AU 和 VST3**，以及 **Windows 的 VST3**。

![Emotional Particle 0.7.0 梦幻预设的实际播放界面](docs/preview.png)

*梦幻 · Floating Memories，截自 macOS 上的 0.7.0 JUCE 插件编辑器。*

**版本说明**　下方截图来自 [0.7.0 开发分支](https://github.com/yunm4833-design/Emotional-Particle/tree/feature/prism-moods)。主分支和 0.6.3 发布包仍保留原来的界面。

## 从一段声音开始

1. 把插件插入音频轨道。想做细碎的故障贝斯，可以先选 **Anxious**。想让和弦更宽、更柔和，可以从 **Dreamy** 开始。
2. 转动 **Intensity**，控制颗粒的随机变化。打开 **Sound Details**，用 **Mix** 单独调节湿声比例。调到 0% 后只保留干声，输出增益仍然生效。
3. 打开 **Freeze**，停止向四秒立体声缓冲区写入新声音。用 **Position**、**Pitch** 和 **Reverse** 改变这段声音的读取位置、音高和播放方向。冻结的音频不会随工程保存，想保留这段效果，请将它录制或导出为音频。

引擎最多同时处理 128 个颗粒，心情之间用 800 毫秒平滑过渡。波形两侧有四个常用旋钮，展开 Sound Details 后还能调节另外八项参数，包括立体声宽度、音色、动态变化和失真驱动量。

## 八种心情

0.7.0 将 Blender Cycles 预渲染的玻璃光球和光轨，与 JUCE 实时绘制的波形及颗粒亮点叠加。鼓点或拨弦等瞬态会点亮中央光球。发声颗粒的横向位置由声像和读取偏移决定，纵向位置跟随音高，亮度跟随包络。使用插件无需安装 Blender。[查看场景制作说明](https://github.com/yunm4833-design/Emotional-Particle/blob/feature/prism-moods/docs/PRISM.md)

| **忧郁 · Melancholic**<br>[![忧郁 · Melancholic](docs/moods/Melancholic.png)](docs/moods/Melancholic.png) | **梦幻 · Dreamy**<br>[![梦幻 · Dreamy](docs/moods/Dreamy.png)](docs/moods/Dreamy.png) |
| :---: | :---: |
| **平静 · Calm**<br>[![平静 · Calm](docs/moods/Calm.png)](docs/moods/Calm.png) | **焦虑 · Anxious**<br>[![焦虑 · Anxious](docs/moods/Anxious.png)](docs/moods/Anxious.png) |
| **怀旧 · Nostalgic**<br>[![怀旧 · Nostalgic](docs/moods/Nostalgic.png)](docs/moods/Nostalgic.png) | **希望 · Hopeful**<br>[![希望 · Hopeful](docs/moods/Hopeful.png)](docs/moods/Hopeful.png) |
| **孤独 · Lonely**<br>[![孤独 · Lonely](docs/moods/Lonely.png)](docs/moods/Lonely.png) | **愤怒 · Furious**<br>[![愤怒 · Furious](docs/moods/Furious.png)](docs/moods/Furious.png) |

<details>
<summary>查看 AU 窗口内的 Sound Details 和完整展开界面</summary>

AU 版可通过顶部或底部的 Sound Details 按钮展开面板，窗口高度保持不变。

![AU 版在原窗口内显示八个细节旋钮](docs/preview-au-details.png)

![展开后显示全部十二个细节旋钮](docs/preview-details.png)

</details>

右下角的 **− / +** 可将界面缩放到 50% 至 125%，默认 75%。每个插件实例单独记住缩放比例。宿主支持调整窗口大小时，也可以拖动窗口边角。

## 下载与安装

下载 **0.7.0** 请打开[已通过验证的构建页面](https://github.com/yunm4833-design/Emotional-Particle/actions/runs/50477022116)，在底部 **Artifacts** 选择 `EmotionalParticle-macOS` 或 `EmotionalParticle-Windows`，再解压里面的插件 ZIP。GitHub 可能要求登录，构建产物有保留期限。[历史发布包](https://github.com/yunm4833-design/Emotional-Particle/releases)单独列出。

两个版本使用相同的插件标识和文件名。安装前请关闭宿主并备份旧版。

| 平台 | 插件 | 安装目录 |
| --- | --- | --- |
| macOS 11 及以上，Apple 芯片和 Intel | Logic Pro 使用 AU 的 `.component` | `~/Library/Audio/Plug-Ins/Components/` |
| macOS 11 及以上，Apple 芯片和 Intel | VST3 的 `.vst3` | `~/Library/Audio/Plug-Ins/VST3/` |
| Windows 10／11 x64 | 完整的 `.vst3` 文件夹 | `C:\Program Files\Common Files\VST3` |

重开宿主，必要时重新扫描。Mac 构建使用临时签名，尚未经过 Apple 公证。详见 [macOS 签名说明](docs/MAC-SIGNING.md)。公开安装包只提供上表中的格式，AAX 需要另行取得 SDK 和 PACE 签名授权。

从 0.6 之前的版本升级时，插件会将旧工程中保存的 Mix 偏移量换算为湿声比例。已有的 Mix 自动化现在直接控制湿声比例，请在回放时核对。

## 本地编译

Windows：安装 Visual Studio 2022 的 C++ 桌面开发组件及 CMake，在 PowerShell 运行 `./build-windows.ps1`。

macOS：安装 Xcode 和命令行工具，运行 `./build-macos.sh`。生成 Universal VST3、AU 与独立程序。

构建使用固定提交的 JUCE 7.0.12，脚本自动应用已记录的编译器兼容修补，以及 macOS SDK 原生窗口截图 API 兼容处理。不包含 Avid 的专有 SDK。AAX 操作详见 [docs/AAX.md](docs/AAX.md)。

## 稳定性状态

Live 12.4.16 的崩溃报告显示，异常为 Windows 访问违规，故障线程的栈中包含旋钮绘制、JUCE 描边及堆分配相关地址。当前是根据报告采取修复和缓解措施，仍需要在 Live 上复测，不能保证已彻底解决所有崩溃。

仓库不包含原始崩溃报告、个人工程或 Live 配置。脱敏分析和复测步骤见 [docs/STABILITY.md](docs/STABILITY.md)。

本插件只支持单声道输入/输出和立体声输入/输出。重采样不是带限算法，高音高/失真下可能产生混叠；冻结音频不随工程保存。粒子背景包含艺术化光点，真实颗粒核心单独跟随音频生命周期。

## 许可证

原创代码 MIT；JUCE 7.0.12 使用 GPLv3 或适用的商业许可。组合后的二进制分发须遵守 JUCE 对应许可，不能因为原创代码为 MIT 就忽略它。0.6.3 使用 Questrial，0.7.0 使用 Outfit，两款字体均采用 SIL OFL。AAX SDK 和 PACE 的授权条款单独适用。第三方说明见 THIRD-PARTY.md。
