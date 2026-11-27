import os

# gRPC's bundled c-ares resolver intermittently fails to resolve Flint's hosts
# on macOS ("DNS query cancelled") while the OS resolver works. Prefer the OS
# resolver unless the operator chose otherwise. gRPC reads this once, so it is
# set as early as the package is imported.
os.environ.setdefault("GRPC_DNS_RESOLVER", "native")
