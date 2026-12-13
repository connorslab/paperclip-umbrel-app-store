#!/usr/bin/env bash
# Umbrel sources the new exports before replacing the old manifest. Migrate
# only DATUM's old fixed Companion dependency and never overwrite a selection.
(
  cd "$EXPORTS_APP_DIR"
  if [[ -f umbrel-app.yml ]] &&
     [[ "$(yq e '.dependencies[0]' umbrel-app.yml)" == paulscode-knots-blake2b ]]; then
    if [[ ! -e settings.yml ]]; then
      (umask 077; printf 'dependencies:\n  bitcoin: paulscode-knots-blake2b\n' > settings.yml)
    elif [[ "$(yq e '.dependencies.bitcoin == null' settings.yml)" == true ]]; then
      yq e -i '.dependencies.bitcoin = "paulscode-knots-blake2b"' settings.yml
    fi
  fi
)
