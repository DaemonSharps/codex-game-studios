# Security policy

Security fixes target the current Codex Game Studios release. Report a suspected vulnerability privately to the repository maintainer. Include the affected plugin version, operating system, installation method, impact, a minimal reproduction and any suggested mitigation. Omit credentials and private project files. [Private vulnerability reporting](https://github.com/DaemonSharps/codex-game-studios/security/advisories/new)

## Scope

The studio supplies local helpers, optional project hooks, skill instructions and subagent definitions. Please report cases where the plugin executes undisclosed commands, exposes project files or credentials, exceeds the developer's permissions, or silently changes behavior across platforms. For a vulnerability in Codex itself, use [OpenAI's security reporting process](https://openai.com/security-and-privacy/).

## Contributor guidelines

- Document network dependencies and filesystem access. Keep reads of secrets and environment variables to the minimum needed for the documented operation.
- Keep project setup writes within the selected game folder. Report conflicts before applying changes and register optional hooks only when the developer opts in.
- Keep Bash helpers compatible with Git Bash, macOS and Linux. Use portable utilities and test the affected platforms.

## Disclosure

The reporting policy targets acknowledgment within 48 hours, a status update within seven days and resolution of confirmed issues within 90 days. Coordinate public disclosure with the maintainer after a fix ships or at the 90-day mark. Release notes credit reporters who want attribution.
