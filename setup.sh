#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${ROOT}"

info() {
  printf 'setup: %s\n' "$*"
}

die() {
  printf 'setup: %s\n' "$*" >&2
  exit 1
}

have() {
  command -v "$1" >/dev/null 2>&1
}

debian_like() {
  [[ -r /etc/os-release ]] || return 1
  local id id_like
  id="$(. /etc/os-release && printf '%s' "${ID:-}")"
  id_like="$(. /etc/os-release && printf '%s' "${ID_LIKE:-}")"
  [[ "${id}" == "debian" || "${id}" == "ubuntu" || "${id_like}" == *debian* ]]
}

apt_install() {
  local pkg
  local -a missing=()
  for pkg in "$@"; do
    if ! dpkg -s "${pkg}" >/dev/null 2>&1; then
      missing+=("${pkg}")
    fi
  done
  if ((${#missing[@]} == 0)); then
    return 0
  fi
  have sudo || die "sudo is required to install: ${missing[*]}"
  info "installing system packages: ${missing[*]}"
  sudo DEBIAN_FRONTEND=noninteractive apt-get update
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${missing[@]}"
}

ensure_build_deps() {
  if debian_like; then
    local -a pkgs=()
    have cc || pkgs+=(build-essential)
    have pkg-config || pkgs+=(pkg-config)
    if ! dpkg -s libssl-dev >/dev/null 2>&1; then
      pkgs+=(libssl-dev)
    fi
    if ((${#pkgs[@]} > 0)); then
      apt_install "${pkgs[@]}"
    fi
    return 0
  fi
  have cc || die "a C compiler is required"
  have pkg-config || die "pkg-config is required"
}

ensure_rust() {
  if have cargo && have rustc; then
    return 0
  fi
  if debian_like && ! have curl; then
    apt_install curl ca-certificates
  fi
  have curl || die "curl is required to install Rust"
  info "installing Rust"
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --default-toolchain stable --profile minimal
  # shellcheck disable=SC1091
  source "${HOME}/.cargo/env"
  have cargo && have rustc || die "Rust installation did not provide cargo and rustc"
}

# cargo-make accepts --version only as "cargo-make make --version".
version_line() {
  local binary="$1"
  local output
  if [[ "${binary}" == "cargo-make" ]]; then
    output="$(cargo-make make --version)"
  else
    output="$("${binary}" --version)"
  fi
  printf '%s\n' "${output%%$'\n'*}"
}

ensure_tool() {
  local package="$1"
  local binary="$2"
  if have "${binary}"; then
    info "${binary} already installed ($(version_line "${binary}"))"
    return 0
  fi
  info "installing ${package}"
  cargo install --locked "${package}"
  have "${binary}" || die "missing ${binary} after installing ${package}"
}

ensure_fonts() {
  local -a packages=(
    fonts-liberation
    fonts-crosextra-carlito
    fonts-crosextra-caladea
    fonts-dejavu-core
    fonts-jetbrains-mono
  )
  if ! debian_like; then
    die "install these font packages before setup: ${packages[*]}"
  fi
  apt_install "${packages[@]}"
  local family
  for family in "Liberation Sans" "JetBrains Mono"; do
    if ! typst fonts --font-path "${ROOT}/20-assets/00-fonts" | grep -qx "${family}"; then
      die "typst cannot see ${family} after the font install"
    fi
  done
}

ensure_python() {
  if debian_like; then
    local -a pkgs=()
    have python3 || pkgs+=(python3)
    dpkg -s python3-venv >/dev/null 2>&1 || pkgs+=(python3-venv)
    dpkg -s python3-pip >/dev/null 2>&1 || pkgs+=(python3-pip)
    if ((${#pkgs[@]} > 0)); then
      apt_install "${pkgs[@]}"
    fi
  fi
  have python3 || die "python3 is required"
}

VENV=""

cleanup_python() {
  if [[ -n "${VENV}" ]]; then
    rm -rf "${VENV}"
  fi
  rm -rf "${ROOT}/setup/__pycache__"
}

main() {
  ensure_rust
  if ! have typst || ! have cargo-make; then
    ensure_build_deps
  fi
  ensure_tool typst-cli typst
  ensure_tool cargo-make cargo-make
  ensure_fonts
  ensure_python

  VENV="$(mktemp -d "${TMPDIR:-/tmp}/dhbw-setup.XXXXXX")"
  trap cleanup_python EXIT
  python3 -m venv "${VENV}"
  "${VENV}/bin/pip" install --disable-pip-version-check --no-cache-dir --quiet rich questionary
  "${VENV}/bin/python" "${ROOT}/setup/wizard.py"
  cleanup_python
  trap - EXIT
  rm -rf "${ROOT}/setup"
  rm -f -- "${ROOT}/setup.sh"
  info "setup.sh wurde entfernt."
}

main "$@"
