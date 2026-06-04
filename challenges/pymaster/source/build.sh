#/bin/sh

set -e

PYTHON_DOWNLOAD_LINK="https://github.com/astral-sh/python-build-standalone/releases/download/20250409/cpython-3.9.22+20250409-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
PYTHON_VERSION="3.9"
PYTHON_ROOT="python"
PYTHON_BIN_PATH="$PYTHON_ROOT/bin"
PYTHON_LIB_PATH="$PYTHON_ROOT/lib/python$PYTHON_VERSION"

PATCH_FILE_PATH="lib.patch"
PATCH_PATH="patch"

SCRIPT_NAME="pymaster"

setup() {
    curl -L $PYTHON_DOWNLOAD_LINK | tar xz
    $PYTHON_BIN_PATH/pip install --no-cache-dir pyinstaller
}

create_patch() {
    cwd=$(pwd)
    cd $PATCH_PATH
    diff -ruN a/ b/ > $cwd/$PATCH_FILE_PATH || true
    cd $cwd
}

build() {
    undo() {
        patch -R -p1 -d$PYTHON_LIB_PATH < $PATCH_FILE_PATH
    }

    patch -p1 -d$PYTHON_LIB_PATH < $PATCH_FILE_PATH
    trap undo EXIT

    $PYTHON_BIN_PATH/pyinstaller -Fs $SCRIPT_NAME.py
    rm -rf build/ $SCRIPT_NAME.spec
}

options=$(getopt -l "setup,create-patch,build" -- "" "$@")
eval set -- "$options"

run_setup=false
run_create_patch=false
run_build=false

while true; do
case "$1" in
    --setup)
        run_setup=true
        shift
        ;;
    --create-patch)
        run_create_patch=true
        shift
        ;;
    --build)
        run_build=true
        shift
        ;;
    --)
        shift
        break
        ;;
esac
done

if $run_setup; then
    setup
fi

if $run_create_patch; then
    create_patch
fi

if $run_build; then
    build
fi
