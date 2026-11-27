#!/usr/bin/env bash
# Regenerate gRPC stubs from Flint's published proto.
# grpcio-tools must match the protobuf runtime Hummingbot pins (5.29.x -> grpcio-tools 1.71.0).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-.venv/bin/python}"
curl -fsSL https://docs.flintlabs.dev/api.proto -o proto/flint_api.proto
# The published bundle references GetMakerSpec/PreviewMakerSpec/PreviewMakerTransfer
# request/response messages it never defines, so protoc rejects it. Drop those three
# admin RPCs (the connector does not use them). See NOTES.md.
"$PY" - <<'PYEOF'
import re
p = "proto/flint_api.proto"; s = open(p).read()
for rpc in ["GetMakerSpec", "PreviewMakerSpec", "PreviewMakerTransfer"]:
    if not re.search(r"^message %sRequest \{" % rpc, s, re.M):
        s = re.sub(r"\n  rpc %s\([^)]*\)\s*returns \([^)]*\);" % rpc,
                   "\n  // [removed locally: upstream bundle omits %s messages]" % rpc, s)
open(p, "w").write(s)
PYEOF
"$PY" -m grpc_tools.protoc -Iproto --python_out=connector/flint/proto \
  --grpc_python_out=connector/flint/proto --pyi_out=connector/flint/proto proto/flint_api.proto
sed -i.bak 's/^import flint_api_pb2 as/from . import flint_api_pb2 as/' connector/flint/proto/flint_api_pb2_grpc.py
rm -f connector/flint/proto/flint_api_pb2_grpc.py.bak
echo "stubs regenerated"
