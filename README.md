meta-zot
========

Recipe for the [zot](https://zotregistry.dev/) OCI container registry and its
`zli` command line client. Only `do_fetch` downloads anything: the Go modules
are `gomod://` entries in `SRC_URI`, the web UI is a prebuilt tarball, and the
Go toolchain is not allowed to update itself.

Dependencies
------------

- openembedded-core, branch: wrynose
- meta-lts-mixins, branch: wrynose/go (zot needs Go 1.27)

Usage
-----

    bitbake zot

The default configuration listens on 127.0.0.1:8080 without authentication.
Set up authentication and TLS in `/etc/zot/config.json` before you open it to
the network.

To run the runtime test in QEMU:

    bitbake-config-build enable-fragment zot/testimage
    bitbake core-image-minimal
    bitbake -c testimage core-image-minimal

The fragment allows root login without a password, so do not use it for a
product image.

Upgrading zot
-------------

1. Rename the recipe and update `SRCREV`, `ZUI_VERSION` and the checksum of
   `zui.tgz`. `ZUI_VERSION` must match the zot Makefile.
2. Run `bitbake -c update_modules zot` to generate `zot-go-mods.inc` and
   `zot-licenses.inc`. Add licenses that it reports as unknown to
   `files/license-hashes.csv`, and run it again.
3. Update `zot-notices.inc` with the NOTICE, PATENTS and additional license
   files of the modules.
4. Update `zot-ui-npm.inc` from `package-lock.json` in project-zot/zui at
   `ZUI_VERSION`.

License
-------

The metadata is MIT licensed, see COPYING.MIT.
