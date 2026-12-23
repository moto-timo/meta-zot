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

License
-------

The metadata is MIT licensed, see COPYING.MIT.
