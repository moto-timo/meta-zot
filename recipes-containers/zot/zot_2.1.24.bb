SUMMARY = "OCI-native container image registry"
DESCRIPTION = "Vendor-neutral container image registry that implements the OCI Distribution and OCI Image specifications."
HOMEPAGE = "https://zotregistry.dev/"
BUGTRACKER = "https://github.com/project-zot/zot/issues"
SECTION = "network"

# zot and zui are Apache-2.0, the others are for the npm packages in zui.tgz.
LICENSE = "Apache-2.0 & 0BSD & BSD-3-Clause & ISC & MIT"
LIC_FILES_CHKSUM = "\
    file://src/${GO_IMPORT}/LICENSE;md5=10e0642f45b2526b1de0e852b1764336 \
    file://src/${GO_IMPORT}/NOTICE;md5=a981154e3876a4a3e2643a35eed8b8f8 \
    file://${UNPACKDIR}/zui-LICENSE-${ZUI_VERSION};md5=86d3f3a95c324c9479bd8986968f4327 \
"

# Must match ZUI_VERSION in the zot Makefile, which would download it with curl.
ZUI_VERSION = "commit-4496ae6"

SRC_URI = "\
    git://github.com/project-zot/zot;protocol=https;branch=main;destsuffix=${GO_SRCURI_DESTSUFFIX} \
    https://github.com/project-zot/zui/releases/download/${ZUI_VERSION}/zui.tgz;name=zui;downloadfilename=zui-${ZUI_VERSION}.tgz;subdir=${GO_SRCURI_DESTSUFFIX}pkg/extensions \
    https://raw.githubusercontent.com/project-zot/zui/${ZUI_VERSION}/LICENSE;name=zui-license;downloadfilename=zui-LICENSE-${ZUI_VERSION} \
    file://config.json \
    file://0001-go.mod-update-golang.org-x-net-to-v0.64.0.patch;patchdir=src/${GO_IMPORT} \
"
SRC_URI[zui.sha256sum] = "8b23ed53887ddd8ac93382861da9d142efd6fc0d864648cd11bcd37035ca599b"
SRC_URI[zui-license.sha256sum] = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
SRCREV = "03c9d02098a5a632d6a022bc4efb631bdf271bd4"

# Both files come from the wrynose branch, as scarthgap has no do_update_modules.
require ${BPN}-go-mods.inc
require ${BPN}-licenses.inc
require ${BPN}-notices.inc

GO_IMPORT = "zotregistry.dev/zot/v2"
GO_INSTALL = "${GO_IMPORT}/cmd/zot ${GO_IMPORT}/cmd/zli"

# Needs Go 1.27, from the scarthgap/go branch of meta-lts-mixins.
inherit go-mod systemd useradd

# Newer releases set these in bitbake.conf, go.bbclass and go-mod.bbclass.
UNPACKDIR = "${WORKDIR}"
GO_SRCURI_DESTSUFFIX = "${BP}/src/${GO_IMPORT}/"
GOMODCACHE = "${S}/pkg/mod"
GO_MOD_CACHE_DIR = "${BP}/pkg/mod"
do_unpack[cleandirs] += "${GOMODCACHE}"
# The license files are in the module zip files, which "go install" unpacks.
addtask do_compile before do_populate_lic

# NVD uses zotregistry, the CVE List uses project-zot.
CVE_PRODUCT = "zotregistry:zot project-zot:zot"

# The Makefile default for EXTENSIONS.
ZOT_EXTENSIONS = "events,imagetrust,lint,metrics,mgmt,profile,scrub,search,sync,ui,userprefs"
export GOFLAGS = "-tags=${ZOT_EXTENSIONS}"
export GOEXPERIMENT = "jsonv2"

# Never download another Go toolchain, and fail at once if a module is missing
# from SRC_URI.
export GOTOOLCHAIN = "local"
export GOPROXY = "off"

# Upstream builds static binaries.
CGO_ENABLED = "0"
GO_LINKSHARED = ""
GO_RPATH = ""

ZOT_BUILDINFO = "${GO_IMPORT}/pkg/buildinfo"
GO_EXTRA_LDFLAGS = "\
    -X ${ZOT_BUILDINFO}.ReleaseTag=v${PV} \
    -X ${ZOT_BUILDINFO}.Commit=${SRCREV} \
    -X ${ZOT_BUILDINFO}.BinaryType=${@d.getVar('ZOT_EXTENSIONS').replace(',', '-')} \
"

do_configure:append() {
	if ! grep -q "^ZUI_VERSION := ${ZUI_VERSION}$" \
		${S}/src/${GO_IMPORT}/Makefile; then
		bbfatal "ZUI_VERSION does not match the zot Makefile"
	fi
}

do_install() {
	install -d ${D}${bindir}
	install -m 0755 ${B}/${GO_BUILD_BINDIR}/zot ${B}/${GO_BUILD_BINDIR}/zli \
		${D}${bindir}/

	install -D -m 0644 ${UNPACKDIR}/config.json \
		${D}${sysconfdir}/zot/config.json
	install -D -m 0644 ${S}/src/${GO_IMPORT}/examples/zot.service \
		${D}${systemd_system_unitdir}/zot.service
	install -d -m 0750 -o zot -g zot ${D}${localstatedir}/lib/zot
}

PACKAGES =+ "zli"
SUMMARY:zli = "Command line client for the zot registry"
FILES:zli = "${bindir}/zli"
# go.bbclass only does this for ${PN}.
INSANE_SKIP:zli += "ldflags"

FILES:${PN} += "${systemd_system_unitdir}"
CONFFILES:${PN} = "${sysconfdir}/zot/config.json"

USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "\
    --system --user-group --no-create-home \
    --home-dir ${localstatedir}/lib/zot \
    --shell /sbin/nologin \
    zot \
"

SYSTEMD_SERVICE:${PN} = "zot.service"

# For TLS to upstream registries with the sync extension.
RRECOMMENDS:${PN} += "ca-certificates"
