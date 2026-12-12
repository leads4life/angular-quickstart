#!/usr/bin/env bash
# Downloads Kokoro-82M v1.0 ONNX model + voice pack (Apache-2.0) and verifies checksums.
set -euo pipefail
DIR="${MB_MODEL_DIR:-$(dirname "$0")/../models}"
mkdir -p "$DIR"
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -f "$DIR/$f" ] || curl -fL -o "$DIR/$f" "$BASE/$f"
done
cd "$DIR"
sha256sum -c - <<SUMS
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  voices-v1.0.bin
SUMS
