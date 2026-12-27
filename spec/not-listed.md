# Not listed

These need third-party packages for their main job. That is fine; they just don't belong in the directory. None of them
claims to be stdlib-only.

| App | First failure | What it needs |
| --- | --- | --- |
| markpickle | `mistune` | One dependency, but it is the Markdown parser. |
| keynest | `do_i_need_to_upgrade` | Also `keyring`, which is where secrets are kept. |
| pydoc_fork | `typing_extensions` | Also `docopt`, `jinja2`, `markdown` and `docutils`. |
| bot_mail | `httpx2` | Also `aiosmtpd`, the mail server. |
| keepachangelog-manager | `tomlkit` | Also `jsonschema`, `packaging` and `semantic_version`. |
| cli_tool_audit | `whichcraft` | Also seven others. |
| bash2yaml, bash2gitlab | `ruamel.yaml` | YAML is the main job. |
| gui4aws | `boto3` | AWS is the main job. |
| openmock | `opensearchpy` | It imitates that library. |
| git_mirror | `git` | Also `PyGithub`, `rich` and others. |
| examexam | `argcomplete` | Also the AI provider libraries, `rich` and `scipy`. |
| safari_writer | `PIL` | The Tk viewer also imports `textual`. |

## Opens, but can't do its main job

- **bluesky-finder:** the pipeline needs `atproto`, `pydantic`, `sqlalchemy` and `openai`.
- **matthewdeanmartin_pypi:** loading a profile needs `pydantic`. Its `all` extra is empty and leaves out `fast`.

## Unrelated

- **bot_mail:** the README says Python 3.14; `pyproject.toml` says 3.13 or newer.
