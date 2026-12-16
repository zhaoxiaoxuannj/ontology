# Commands

本文档列出项目中所有可执行的命令，按类别整理。命令来源仅限于项目 manifest 文件（package.json、Makefile、pom.xml、go.mod 等）和 spec 文档。

## 构建命令

- **前端构建**：`npm run build` — 构建前端生产环境代码，输出到 dist/ 目录。来源：package.json
- **后端依赖安装**：`pip install -r requirements.txt` — 安装 Python 后端依赖。来源：requirements.txt

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

## 测试命令

- **单元测试**：`pytest` — 运行所有单元测试用例。来源：[platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)
- **前端测试**：`npm run test` — 运行前端组件测试。来源：package.json

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

## 启动命令

- **启动后端服务**：`bash start.sh` — 启动 FastAPI 后端服务。来源：[platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)
- **启动前端开发服务器**：`npm run dev` — 启动 Vue 开发服务器，支持热重载。来源：package.json
- **启动调试服务器**：`python backend/app/debug_server.py` — 启动调试模式下的后端服务，支持详细日志输出。来源：[platform-infrastructure §5](../../openspec/specs/platform-infrastructure/spec.md)

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)
> → 详见 [platform-infrastructure §5](../../openspec/specs/platform-infrastructure/spec.md)

## 代码检查命令

- **Python 代码格式化**：`black backend/` — 使用 Black 格式化 Python 代码。来源：backend/ruff.toml
- **Python 类型检查**：`mypy backend/` — 使用 MyPy 进行静态类型检查。来源：backend/ruff.toml
- **前端代码检查**：`npm run lint` — 使用 ESLint 检查前端代码。来源：package.json

> **章节来源**
> → 详见 [platform-infrastructure §2](../../openspec/specs/platform-infrastructure/spec.md)

## 部署命令

（当前未发现明确的部署命令，待补充）

> **章节来源**
> 待补全
