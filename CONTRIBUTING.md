# Contributing to ml-dataset-health-api

Thank you for your interest in contributing to [ml-dataset-health-api](https://github.com/dileepadev/ml-dataset-health-api)! We welcome contributions, including bug fixes, feature enhancements, documentation improvements, and other general improvements.

## Getting Started

1. **Fork the repository**  
   Fork this repository to your GitHub account. This creates a copy of the repository in your account, allowing you to make changes without affecting the original repository.  
   To fork the repository, click the **Fork** button in the top right corner of this page or click [here to fork the repository](https://github.com/dileepadev/ml-dataset-health-api/fork).

2. **Clone your fork**  
   Clone your forked repository to your local machine using the following command:

   ```bash
   git clone https://github.com/<your-username>/ml-dataset-health-api.git
   ```

3. **Create a new branch**  
   Create a new branch for your changes. Follow the [branch naming guidelines](BRANCH_NAMING_GUIDELINES.md).

   ```bash
   git checkout -b your-branch-name
   ```

4. **Make changes and commit**  
   Make your changes and commit them with a descriptive commit message. Follow the [commit message guidelines](COMMIT_MESSAGE_GUIDELINES.md).

   ```bash
   git commit -m "feat: Add a new feature"
   ```

5. **Push your changes**  
   Push your changes to your forked repository.

   ```bash
   git push origin your-branch-name
   ```

6. **Submit a pull request**  
   To submit a pull request:
   - Go to your forked repository.
   - Click the **Compare & pull request** button next to your `your-branch-name`.
   - Add a title and description for your pull request. Follow the [pull request guidelines](PULL_REQUEST_GUIDELINES.md).
   - Click **Create pull request** and remember to add the relevant labels using the [pull request template](.github/PULL_REQUEST_TEMPLATE.md).

## Development Setup

This project uses [uv](https://docs.astral.sh/uv/) for environments and packaging. Python 3.14 or newer is required — the version is pinned in [.python-version](.python-version), and `uv` fetches it if it is missing.

```bash
# Install dependencies (creates .venv automatically)
uv sync --all-groups

# Run the service locally
uv run fastapi dev app/main.py

# Run the test suite
uv run pytest

# Lint and format - both must pass before you open a PR
uv run ruff check .
uv run ruff format .
```

[CI](.github/workflows/ci.yml) runs the same checks on every pull request, lints the Markdown files, and profiles a sample dataset against a running service.

There is no need to activate the virtual environment; prefix commands with `uv run`. See [docs/getting-started.md](docs/getting-started.md) for the full walkthrough.

### Code style

Style is enforced by `ruff`, configured in [pyproject.toml](pyproject.toml) — there is no separate style document to read. Run `ruff format` rather than hand-wrapping lines; the project uses a 96-character limit, not ruff's default.

Two conventions the tooling cannot enforce, both of which matter here:

- **`app/profiling/` never imports FastAPI.** The profiling package takes a DataFrame and returns dictionaries. It raises domain exceptions such as `DatasetError`, and the router translates those into HTTP responses. This is what keeps the analysis logic testable without spinning up the app — see [docs/architecture.md](docs/architecture.md#error-handling).
- **New behaviour ships with tests.** Every profiling function has unit tests under [tests/](tests/), and every endpoint has API tests driven by `TestClient`. A change that adds a check or an endpoint without a test will be asked for one.

## Guidelines

- Follow the project's code style.
- Update documentation if necessary.
- Add tests if applicable.
- Ensure all tests pass before submitting your changes.
- Keep your pull request focused and avoid unrelated changes.
- Refer to the following templates and guidelines before submitting your changes:
  - [ml-dataset-health-api/](./) - Root directory of the repository
    - [.github/](./.github) - GitHub-specific files (workflows, templates, etc.)
      - [workflows/ci.yml](./.github/workflows/ci.yml) - Checks that run on every pull request
      - [ISSUE_TEMPLATE/](./.github/ISSUE_TEMPLATE) - Contains all issue templates
        - [bug_report.md](./.github/ISSUE_TEMPLATE/bug_report.md) - Template for reporting bugs
        - [documentation_update.md](./.github/ISSUE_TEMPLATE/documentation_update.md) - Template for documentation updates
        - [feature_request.md](./.github/ISSUE_TEMPLATE/feature_request.md) - Template for suggesting new features
        - [feedback.md](./.github/ISSUE_TEMPLATE/feedback.md) - Template for general feedback
        - [other.md](./.github/ISSUE_TEMPLATE/other.md) - Template for other types of issues
      - [PULL_REQUEST_TEMPLATE.md](./.github/PULL_REQUEST_TEMPLATE.md) - Template for pull request submissions
    - [docs/](./docs) - Project documentation
    - [BRANCH_NAMING_GUIDELINES.md](./BRANCH_NAMING_GUIDELINES.md) - Branch naming rules
    - [CHANGELOG.md](./CHANGELOG.md) - Record of project changes
    - [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) - Contributor behavior guidelines
    - [COMMIT_MESSAGE_GUIDELINES.md](./COMMIT_MESSAGE_GUIDELINES.md) - Rules for writing commit messages
    - [CONTRIBUTING.md](./CONTRIBUTING.md) - How to contribute to the project
    - [LICENSE](./LICENSE) - Project license
    - [PULL_REQUEST_GUIDELINES.md](./PULL_REQUEST_GUIDELINES.md) - Pull request submission guidelines
    - [README.md](./README.md) - Project overview
    - [SECURITY.md](./SECURITY.md) - Security policy and reporting
    - [TODO.md](./TODO.md) - Tasks planned for future releases
    - [VERSIONING.md](./VERSIONING.md) - Versioning strategy for the project

## Code of Conduct

This project adheres to the **Contributor Covenant Code of Conduct**. By participating, you agree to abide by its terms.  
Read the full Contributor Covenant Code of Conduct in the [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) file.

## Contact

If you have any questions or suggestions regarding these community standards, feel free to open an issue or submit a pull request in this repository.

You can also reach me via email at: **<contact@dileepa.dev>**
