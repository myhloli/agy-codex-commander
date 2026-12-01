<p align="center"><img src="./assets/logo.svg" width="96" height="96" alt="Codex Commander Logo" /></p>
<h1 align="center">Codex Commander</h1>
<p align="center">Gemini 负责设计和验收，本地 Codex 负责执行。</p>

[English](./README.md) | 简体中文

[![MIT License](https://img.shields.io/badge/license-MIT-4338CA)](./LICENSE)
[![Antigravity Plugin](https://img.shields.io/badge/Antigravity-plugin-334155)](https://antigravity.google/docs/plugins)
[![Codex CLI](https://img.shields.io/badge/Codex-CLI-0E7490)](https://github.com/openai/codex)

## 为什么用 Codex Commander？

如果 Gemini 的对话额度紧张，本地 Codex 却还有余量，可以把仓库扫描、数百张图片的标注或跨文件实现交给 Codex。你仍然在 Antigravity 里和 Gemini 商量接口、取舍与验收标准，由 Gemini 对照原始输入检查结果。

插件分两层加载。[常驻规则](./rules/AGENTS.md)只负责判断谁来做，简单问答或单文件的几行修改由 Gemini 直接完成。需要委派时再加载[调度技能](./skills/codex-dispatch/SKILL.md)，读取命令、任务说明模板和验收步骤。

## 架构

```mermaid
flowchart LR
    U["用户"] --> G["Gemini · 设计方案并编写任务说明"]
    G --> S["Sol · 扫描或标注"]
    G --> A["Astra · 实现或重构"]
    S --> V["Gemini · 核对证据"]
    A --> V
    V --> R["向用户报告结果"]
    V -->|返工| A
```

## 三层分工

| 角色 | 典型任务 | 验收依据 |
| --- | --- | --- |
| Antigravity 中的 Gemini | 澄清需求、权衡方案、编写任务说明、验收 | 设计决策和独立核验结果 |
| Codex `gpt-6.2-sol` · high | 查找调用方、分析日志、标注图片、批量跑测试 | 源码位置、标注记录、测试结果 |
| Codex `gpt-6.2-astra` · high | 实现功能、定位缺陷、跨文件重构 | 工作区差异和针对性回归结果 |

## 安装

准备好 Antigravity App、IDE 或 CLI，在本机安装并登录 Codex，确保能从 `PATH` 找到 `codex`。检查当前账号是否支持默认模型，也可以按下文调整。以下三种安装方式任选其一。

**1. 使用 Antigravity CLI 安装**

```sh
agy plugin install myhloli/agy-codex-commander
agy plugin list
```

如果当前版本要求完整 GitHub 地址，运行 `agy plugin install https://github.com/myhloli/agy-codex-commander`，并在列表中确认插件名为 `codex-commander`（详见 [Antigravity 插件文档](https://antigravity.google/docs/plugins)）。

**2. 克隆到当前用户的全局插件目录**

macOS 或 Linux：

```sh
git clone https://github.com/myhloli/agy-codex-commander.git ~/.gemini/config/plugins/codex-commander
```

Windows PowerShell：

```powershell
git clone https://github.com/myhloli/agy-codex-commander.git "$env:USERPROFILE\.gemini\config\plugins\codex-commander"
```

**3. 在团队工作区共享**

在团队 Git 仓库根目录添加子模块，从而固定插件版本。将子模块记录和 `.gitmodules` 一起提交团队评审。其他成员可以用第二条命令初始化该版本。

```sh
git submodule add https://github.com/myhloli/agy-codex-commander.git .agents/plugins/codex-commander
```

```sh
git submodule update --init .agents/plugins/codex-commander
```

## 自定义

切换模型或推理强度时，需要同时更新分工规则和技能里的命令模板，详见[模型预设指南](./skills/codex-dispatch/references/model-presets.md)。

要启用或停用插件，在 Antigravity App 打开 **Customizations → Installed**，找到 **Codex Commander** 并切换 **Enable** / **Disable**（详见[插件管理说明](https://antigravity.google/docs/plugins)）。

## 工作流示例

- **改造 CSV 流式导出。** 先让 Gemini 明确空输入和引号转义的行为，再委派 `gpt-6.2-astra` 实现并运行导出测试。Gemini 验收时查看 `git diff`，并用已有样例逐字节比对导出结果。
- **批量标注扫描页。** 提供图片和定义文件名、标签字段的 JSON Schema。Gemini 按批次交给 `gpt-6.2-sol`，每张图传一个 `-i`，用 `--output-schema` 约束输出；合并时核对文件名有无遗漏或重复，再打开有歧义的原图抽查。完整范例见[任务说明和 Schema 示例](./skills/codex-dispatch/references/brief-examples.md)。

## 设计细节与常见问题

**为什么每次都传三个参数？** `-m`、`-c model_reasoning_effort=high` 和 `-s` 分别固定模型、推理强度和工作进程的沙箱范围，避免个人配置改变本次任务的执行条件。

**在哪里看会话记录？** 调度命令省略 `--ephemeral`，让 Codex 将 JSONL 会话记录保存在 `~/.codex/sessions/`，供审计和 CC Switch 等用量工具读取。`-o` 指定的文件单独保存本次任务的最终答复。

**怎样减少重复授权弹窗？** 命令直接以 `codex exec` 开头，用固定路径读取任务说明，方便宿主匹配已有的前缀授权。实际执行权限仍由宿主决定。

**如何更新？** 手动全局安装时，在克隆目录运行 `git pull --ff-only`。团队子模块在父仓库评审并更新固定版本。CLI 安装的副本可从原来源重新安装，再用 `agy plugin list` 确认。

## 许可证

版权所有 © 2026 myhloli。[MIT 许可证](./LICENSE)
