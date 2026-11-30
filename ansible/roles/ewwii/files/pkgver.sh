pkgver() {
  cd "$srcdir/ewwii"
  local crate_version commit_count commit
  crate_version=$(grep -m1 '^version' crates/ewwii/Cargo.toml | cut -d '"' -f 2)
  commit_count=$(git rev-list --count HEAD)
  commit=$(git rev-parse --short HEAD)
  echo "$crate_version.r$commit_count.g$commit"
}
