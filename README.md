meta-zot
========

Recipe for the [zot](https://zotregistry.dev/) OCI container registry and its
`zli` command line client. Only `do_fetch` downloads anything: the Go modules
are `gomod://` entries in `SRC_URI`, the web UI is a prebuilt tarball, and the
Go toolchain is not allowed to update itself.

Dependencies
------------

- openembedded-core, branch: scarthgap
- meta-lts-mixins, branch: scarthgap/go (zot needs Go 1.27)

Usage
-----

    bitbake zot

The default configuration listens on 127.0.0.1:8080 without authentication.
Set up authentication and TLS in `/etc/zot/config.json` before you open it to
the network.

To run the runtime test in QEMU, add this to `local.conf`. It allows root login
without a password, so do not use it for a product image.

    IMAGE_INSTALL:append:pn-core-image-minimal = " zot zli curl"
    EXTRA_IMAGE_FEATURES += "allow-empty-password empty-root-password allow-root-login ssh-server-dropbear"
    IMAGE_CLASSES += "testimage"
    TEST_SUITES:pn-core-image-minimal = "ping ssh zot"
    TEST_RUNQEMUPARAMS = "slirp"

Then run `bitbake core-image-minimal` and `bitbake -c testimage core-image-minimal`.

Differences from the wrynose branch
-----------------------------------

- BitBake 2.8 has no `gomod://` fetcher, so `lib/zotfetch/gomod.py` adds it.
- There is no `do_update_modules`. Upgrade zot on the wrynose branch first, and
  copy `zot-go-mods.inc`, `zot-licenses.inc` and `zot-notices.inc`.
- The SBOM does not list the Go modules and npm packages by package URL. Scan
  the binaries with `govulncheck -mode=binary`.

License
-------

The metadata is MIT licensed, see COPYING.MIT. `lib/zotfetch` comes from BitBake and
is GPL-2.0-only.
