# Learning Log

## New Tool: GitHub Actions

Before this project, GitHub Actions had not been used in the course sessional. It was chosen because it provides automated verification and visible CI evidence after every push or pull request.

### Applied Use

- Added `.github/workflows/ci.yml`.
- Configured Python setup and dependency installation.
- Configured Pytest with coverage execution.
- Made the workflow upload the HTML coverage report as an artifact.

### Alternative Considered

Jenkins was considered, but GitHub Actions was easier to connect directly to GitHub and required less server setup for this project.
