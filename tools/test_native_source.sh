#!/usr/bin/env bash
# Run the existing source-only test targets without generated banks or proprietary inputs.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
upstream="$(cd "${1:?Usage: bash tools/test_native_source.sh CLEAN_NDSRECOMP_CHECKOUT}" && pwd)"
expected=e4a7f419eef6610e7e29df5aed96aa7a700cd493
core_expected=90b6c510a7471c9c7146c0e8c8f5d9e6d7b13e57
test "$(git -C "$upstream" rev-parse HEAD)" = "$expected"
test "$(git -C "$upstream/external/arm-recomp-core" rev-parse HEAD)" = "$core_expected"
# Fail closed on a dirty source checkout rather than testing a different patch.
test -z "$(git -C "$upstream" status --porcelain --untracked-files=normal)"
patches=("$root"/patches/ndsrecomp-local{,-display,-tests,-third-party}.patch)
git -C "$upstream" apply --check "${patches[@]}"
git -C "$upstream" apply "${patches[@]}"

out="$(mktemp -d)"
trap 'rm -rf -- "$out"' EXIT
cd "$out"
unset CDOS_USA_ROM
compiler="${CXX:-g++}"
"$compiler" --version
src="$upstream/runner/src"
tests="$upstream/runner/tests"
support="$upstream/recompiler/support"
flags=(-std=c++20 -O0 -g -UNDEBUG -pthread "-I$src" "-I$support"
       "-I$upstream/recompiler/armv4t" "-I$upstream/external/arm-recomp-core/common")
run_test() {
  local name="$1"
  shift
  printf '\nBuilding and executing %s (assertions enabled)\n' "$name"
  "$compiler" "${flags[@]}" "$tests/$name.cpp" "$@" -o "$out/$name"
  "$out/$name"
  printf 'PASS %s\n' "$name"
}
run_test title_patches_test "$src/title_patches.cpp" "$src/dos_wide_logger.cpp"
run_test screen_layout_test
run_test battery_save_test "$src/battery_save.cpp"
run_test dos_nds_rom_audit_test "$src/dos_nds_rom_audit.cpp"
run_test dos_enhancements_test \
  "$src/dos_custom_music.cpp" "$src/dos_enhancements.cpp" \
  "$src/dos_gpu_shader.cpp" "$src/dos_i18n.cpp" "$src/dos_ui_widgets.cpp" \
  "$src/dos_intro_player.cpp" "$src/dos_mod_profile.cpp" "$src/dos_mod_registry.cpp" \
  "$src/dos_nds_rom_audit.cpp" "$src/dos_rom_patch.cpp" "$src/dos_seed_mutator.cpp" \
  "$support/sha1.cpp"
printf '\nROM-free native test targets passed: 5/5\n'
