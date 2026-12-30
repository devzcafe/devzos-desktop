# Programs of the developer environments (Devz Corner). Only folders that are there are added, nothing is started.
__a() { [ -d "$1" ] && case ":$PATH:" in *":$1:"*) ;; *) PATH=$1:$PATH;; esac; return 0; }
__a "$HOME/go/bin"; __a "$HOME/.cargo/bin"; __a "$HOME/flutter/bin"; __a "$HOME/.local/bin"
if [ -d "$HOME/Android/Sdk" ]; then export ANDROID_HOME="$HOME/Android/Sdk"; __a "$ANDROID_HOME/platform-tools"; __a "$ANDROID_HOME/cmdline-tools/latest/bin"; fi
if [ -r "$HOME/.nvm/alias/default" ]; then
  export NVM_DIR="$HOME/.nvm"; read -r __v < "$NVM_DIR/alias/default"; __d=; for __x in "$NVM_DIR/versions/node/v${__v#v}" "$NVM_DIR/versions/node/v${__v#v}".*; do [ -d "$__x/bin" ] && __d=$__x/bin; done
  case ":$PATH:" in *"/.nvm/versions/node/"*) ;; *) [ -n "$__d" ] && __a "$__d";; esac; unset __v __d __x
  # nvm itself is slow to read, so that happens when it is first used
  [ -n "$BASH_VERSION" ] && ! type nvm >/dev/null 2>&1 && nvm() { unset -f nvm; . "$NVM_DIR/nvm.sh" --no-use; nvm "$@"; }
fi
export PATH; unset -f __a; :
