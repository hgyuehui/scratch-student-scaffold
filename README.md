# Scratch 学生创作助手

把学生的故事、游戏规则和角色设计做成可编辑的 Scratch 3 作品。每个示例都包含原创舞台、角色造型和原生积木。

[下载 Skill](https://github.com/hgyuehui/scratch-student-scaffold/archive/refs/heads/main.zip) · [三个示例](examples) · [教学与生成规则](SKILL.md)

## 用一句话开始

```text
请用 scratch-student-scaffold 做一个《收集星光》的游戏。
夜空中有一只萤火虫，每点中一次就得到一点星光，它会飞到随机位置。
集齐五点就结束，点绿旗可以重玩。请设计背景和角色，给我 .sb3。
```

助手会先确认玩法。确认后，在 Scratch 3 里选择「文件 → 从电脑中上传」，打开 [Firefly.sb3](examples/Firefly.sb3)。点绿旗，再点萤火虫。第五次点击后它会回到中心。再点一次，分数还会增加吗？

![收集星光在 Mind+ 实时模式中的兼容预览，左侧是逻辑，右侧是舞台](examples/editor.png)

上图为 Mind+ 实时模式打开标准 SB3 的实测截图。[查看原画](examples/preview.png)

## 再试两个作品

| 作品 | 体验 | 下一句可以这样说 |
| --- | --- | --- |
| [月夜飞行 · 动画](examples/Flight.sb3) | 萤火虫掠过山谷，向月亮道晚安 | 让它在山谷里停两秒，再飞到月亮旁边。 |
| [月光问答 · 互动](examples/MoonQuiz.sb3) | 输入答案后按回车，观察两种反馈 | 答错时再给一次机会，答对时让角色跳起来。 |

点击工程文件页的 Download raw file 可单独下载，也可以从整个 ZIP 的 examples 目录打开。修改已有作品时附上原文件，说明想保留和改变的部分。

## 安装

解压 ZIP，将含 SKILL.md 的目录改名为 `scratch-student-scaffold`，放进 AI 助手的技能目录，再重新加载。Windows 常用位置为 `%USERPROFILE%\.codex\skills` 或 `%USERPROFILE%\.workbuddy\skills`。需要支持本地文件操作的 AI 助手和 Python 3.10+。助手负责理解需求并编排积木，Python 工具生成工程、检查连接和保留素材。

## 开发与验证

```bash
python scripts/examples.py output
python scripts/catalog.py examples/Firefly.sb3 --query operator
python scripts/native.py check examples/Firefly.sb3
python tests/smoke.py
```

三个作品均用 Scratch VM 跑过逻辑测试。游戏已测记分、终局和重玩，动画已测终点，问答已测输入后结束。静态测试覆盖素材解析、修改后重新打包及错误连接。游戏另在 Mind+ 检查了绿旗启动和画面。尚未在 Scratch 官方编辑器逐项试玩。

如需复现逻辑测试，可在独立环境安装 `scratch-vm@5.0.300` 和 `scratch-storage@6.2.1`，在项目根目录运行 `node tests/vm.cjs`。无渲染器时会提示无法显示造型，逻辑测试不会判断画面。

本项目为独立教学工具。分享作品前请检查素材授权和隐私。
