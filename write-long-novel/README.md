# 长篇小说工作流 · Write Long Novel

用于规划、恢复、续写和审校长篇小说的 AI 技能包。它把正文、设定、写作授权、独立审校与归档状态分开维护，支持逐章定稿和暂定长稿两种模式。

这不是小说正文，也不是独立运行的写作软件。需要支持读取技能文件的 AI 助手；两个 Python 脚本提供辅助检查，不会自行完成全部创作与人工判断。

## 第一次上传 GitHub：只看这里

1. 解压下载的 ZIP，打开里面的 `write-long-novel` 文件夹。
2. 在 GitHub 新建仓库，名称可填 `write-long-novel`。准备公开分享时可选 **Public（公开）**；如果还想先检查一遍，可暂选 **Private（私有）**，检查后再改为公开。不要自动添加 README、LICENSE 或 .gitignore，本包已经包含。
3. 打开仓库，选择 **Add file → Upload files**；空仓库可点击 **uploading an existing file**。
4. 将 `write-long-novel` 文件夹里面的全部文件和子文件夹拖入上传区，保留原有目录结构。不要只上传 ZIP，也不要只挑 `SKILL.md`。若系统隐藏 `.gitignore`，显示隐藏文件后一起上传。
5. 等文件上传完成，填写提交说明，例如 `Add novel workflow skill`，点击 **Commit changes**。
6. 回到仓库首页，应直接看到 `README.md`、`SKILL.md`、`references`、`templates`、`scripts`、`tests` 等；如果首页只有 ZIP，说明还没有展开上传。

本包只做文件准备，没有替你创建仓库、上传或公开。此版本按发布者已确认的分享意愿使用 MIT 许可证。上传前请阅读 [发布前检查.md](发布前检查.md)，不要额外混入私人稿件或不属于你的第三方文件。

GitHub 上传操作参考：[官方文档](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)。

## 哪些文件有什么用

- `SKILL.md`：技能的正式入口及完整运行规则。
- `agents/openai.yaml`、`assets/icon.svg`：名称、调用提示和图标。
- `references/`：项目结构、叙事设计、审校、角色分工与可选平台适配。
- `templates/`：通用空白模板，不是某部小说的私密设定。
- `scripts/`：章节导入审计和项目一致性校验工具。
- `tests/`：校验器的自动回归测试，含合成测试数据。
- `00_项目导航.md`：导出包文件导航。
- `发布前检查.md`：整理改动、检查结果与范围限制。
- `LICENSE`：MIT 许可证及版权署名。
- `FILELIST.sha256`：文件清单与 SHA-256 校验值，不含清单自身。

请把自己的小说项目放在本技能目录之外。不要把真实正文、人物设定、账号文件或聊天记录放进此仓库再公开。

## 如何使用

在支持自定义技能的客户端中安装整个技能目录，具体入口以该客户端当前说明为准。仅把它上传 GitHub 不等于已经安装。若客户端不支持安装，可提供完整文件目录，要求助手先阅读 `SKILL.md`，再按任务加载相关引用文件。

示例指令：

> 使用 write-long-novel 工作流，先检查我提供的小说资料是否完整，再帮我规划下一阶段。不要未经批准修改已经定稿的章节。

工作流涉及授权、归档和多角色审校，执行时仍需核对助手是否真正读到了必要文件；结构校验通过不代表文学质量或版权已经获得保证。

## 脚本与测试（可选）

脚本只依赖 Python 标准库。建议 Python 3.10 或更新版本；本次实际验证环境见发布前检查。

在本目录打开终端：

```bash
python3 -m unittest discover -s tests -v
python3 scripts/audit_novel.py --help
python3 scripts/validate_project.py --help
```

Windows 可将 `python3` 换成已安装环境对应的 `python` 或 `py`。

`validate_project.py` 的输入是遵循工作流结构的小说项目目录，不是本技能目录。`audit_novel.py` 识别 Markdown 一级标题形式的章节，例如 `# 第1章 标题`。输出参数可能写入文件，应先备份并指向独立输出目录；不要对唯一的原稿直接操作。

## 许可证

本工作流采用 [MIT 许可证](LICENSE)，允许使用、修改、分享和商业使用，须保留版权及许可声明；不提供保证。完整条款以 LICENSE 为准，文本来源为 [Open Source Initiative 的 MIT 标准文本](https://opensource.org/license/mit)。

此许可针对本工作流包，不授予其中提及的第三方小说、作品标题对应的原著内容或其他第三方材料的权利。技法来源说明予以保留。你自己写作或另行加入的小说正文不会仅因使用本工作流就自动采用 MIT。
