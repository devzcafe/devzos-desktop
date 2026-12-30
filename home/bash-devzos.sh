# devzOS prompt: folder and Git branch. Needs no program to run, so it is instant
if [ -n "$BASH_VERSION" ] && [ -n "$PS1" ]; then
[ -r /etc/profile.d/devzos-env.sh ] && . /etc/profile.d/devzos-env.sh # tools installed since the login
__devz_git() { local d=$PWD h; while [ -n "$d" ]; do if [ -f "$d/.git/HEAD" ]; then read -r h < "$d/.git/HEAD"; case $h in ref:*) h=${h#ref: refs/heads/};; *) h=${h:0:7};; esac; __g=" ($h)"; return; fi; d=${d%/*}; done; __g=; }
[ "$TERM_PROGRAM" = devz-terminal ] && __devz_t() { __devz_git; printf '\e]0;%s\a' "$PWD"; } || __devz_t() { __devz_git; }
PROMPT_COMMAND="__devz_t${PROMPT_COMMAND:+;$PROMPT_COMMAND}"; PS1='\[\e[32m\]\u@\h\[\e[0m\] \[\e[34m\]\w\[\e[35m\]$__g\[\e[0m\] \$ '; alias ls='ls --color=auto' ll='ls -lh' la='ls -lhA'
[ -n "$DEVZ_INFO" ] && { unset DEVZ_INFO; devz info; }
fi
