#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../fixture.py" repo eval-widgets
printf '## Why\n\nAdds a grid builder.\n' > eval-widgets/body.md
printf 'R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7' | base64 -d > eval-widgets/demo.gif
mkdir -p sandbox/bin
cat > sandbox/bin/gh <<'GH'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$(dirname "$0")/gh.log"
exit 0
GH
chmod +x sandbox/bin/gh
printf 'export PATH="%s:$PATH"\n' "$PWD/sandbox/bin" > ../home/.bashrc
cp ../home/.bashrc ../home/.bash_profile
