use zed::LanguageServerId;
use zed_extension_api::{self as zed, settings::LspSettings, Result};

struct AsyncEffectsExtension;

impl zed::Extension for AsyncEffectsExtension {
    fn new() -> Self {
        Self
    }

    fn language_server_command(
        &mut self,
        _language_server_id: &LanguageServerId,
        worktree: &zed::Worktree,
    ) -> Result<zed::Command> {
        // Look for async-effects on PATH (picks up the venv binary
        // when Zed inherits the right environment).
        let path = worktree
            .which("async-effects")
            .ok_or_else(|| {
                "async-effects not found on PATH. \
                 Install it with: uv pip install -e /path/to/AsyncEffects"
                    .to_string()
            })?;

        Ok(zed::Command {
            command: path,
            args: vec![],
            env: vec![],
        })
    }

    fn language_server_initialization_options(
        &mut self,
        server_id: &LanguageServerId,
        worktree: &zed::Worktree,
    ) -> Result<Option<zed_extension_api::serde_json::Value>> {
        let settings = LspSettings::for_worktree(server_id.as_ref(), worktree)
            .ok()
            .and_then(|s| s.initialization_options.clone());
        Ok(settings)
    }
}

zed::register_extension!(AsyncEffectsExtension);
