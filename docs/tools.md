# Developer tools

[VS Code](#vs-code) · [`bazel mcp`](#bazel-mcp) · [Tern](#tern)

## VS Code

Download [TruffleStar 0.1.2 for VS Code](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.10/trufflestar-0.1.2.vsix) and choose **Extensions: Install from VSIX** or run `code --install-extension trufflestar-0.1.2.vsix`. Use VS Code 1.102 or newer and Java 25+ on the machine running the extension. Open a trusted workspace and choose **TruffleStar: Check Workspace** to check Java, Banda and the Bazel version pin. Bazelisk and mise installations named `bazel` work. Use **TruffleStar: Select Banda Executable** to pin a path.

- **Debug Build with Banda** runs a real build. Set a breakpoint in a BUILD file or a loaded macro, select the consuming target and inspect locals and stack frames.
- **Debug Current File** runs a macro with TruffleStar’s standalone evaluator. Set `"typeSyntax": true` in a standalone launch configuration for annotated modules. Editing and standalone debugging work without Banda.
- Use **Build** or **Test** above a literal target declaration. The Testing view lists tests, and the Problems panel shows source diagnostics when the extension has a dedicated Bazel event stream.

See the [extension guide](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.10/editors/vscode) for navigation, saved debug configurations and integration with the official Bazel extension.

## `bazel mcp`

Run **TruffleStar: Toggle Banda MCP for This Folder** in VS Code or configure a trusted MCP client to launch `bazel mcp` over stdio from your workspace root. For clients that support `mcpServers`, replace the path with your executable or shim.

```json
{
  "mcpServers": {
    "banda": { "command": "/absolute/path/to/bazel", "args": ["mcp"] }
  }
}
```

Ask the client to call `bazel_query` with `{"args":["//..."]}`. The [15 tools](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.10/integration/native/mcp) reuse the CLI daemon when startup options match. **Use only trusted clients and workspaces.** Bazel commands can execute code, use the network and write files with your account’s permissions.

| Task | Tools |
| --- | --- |
| Inspect the environment | `bazel_info`, `bazel_version`, `bazel_help`, `bazel_license` |
| Explore targets and actions | `bazel_query`, `bazel_cquery`, `bazel_aquery`, `bazel_print_action` |
| Build and test | `bazel_build`, `bazel_test`, `bazel_coverage` |
| Manage dependencies | `bazel_mod`, `bazel_fetch`, `bazel_vendor` |
| Check command flags | `bazel_canonicalize-flags` |

## Tern

With Node.js 22+ installed, choose **TruffleStar: Set Up Bazel in Tern** or [install the Tern plugin manually](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.10/integration/native/tern#set-up-once). Open a new zsh tab in Tern. Your usual `bazel build` opens a live dashboard and `bazel query` shows a table. Tests, coverage and the build phase of `run` work too. Pipes and redirects keep plain output. Set `TERN_TSP=0` to opt out.
